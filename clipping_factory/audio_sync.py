"""Assemble measured TTS utterances and add validated word-level timestamps.

Faster-Whisper word timestamps are speech-recognition-derived estimates, not
phoneme-level ground truth. If its transcript diverges materially from the
script, the engine keeps the original proportional word cues and marks them
as estimates instead of silently publishing a bad alignment.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import shutil
import subprocess
import unicodedata
import wave
from pathlib import Path
from typing import Any


def _duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        if wav.getframerate() <= 0 or wav.getnframes() <= 0:
            raise ValueError(f"invalid or empty WAV: {path.name}")
        return wav.getnframes() / wav.getframerate()


def _normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return "".join(ch for ch in normalized if unicodedata.category(ch)[0] in {"L", "N"})


def _safe_segment_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ValueError(f"audio path escapes voice manifest directory: {relative}")
    if not candidate.is_file():
        raise FileNotFoundError(f"audio segment missing: {relative}")
    return candidate


def _assemble(manifest: dict[str, Any], root: Path, output: Path,
              ffmpeg_bin: str) -> tuple[float, list[dict[str, Any]]]:
    segments = manifest.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ValueError("voice manifest has no audio segments")
    pause_ms = manifest.get("pause_ms", 220)
    if not isinstance(pause_ms, int) or not 0 <= pause_ms <= 2000:
        raise ValueError("voice manifest pause_ms must be between 0 and 2000")

    inputs: list[Path] = []
    timeline: list[dict[str, Any]] = []
    filter_parts: list[str] = []
    concat_labels: list[str] = []
    input_index = 0
    cursor = 0.0
    for index, segment in enumerate(segments):
        audio = _safe_segment_path(root, str(segment.get("audio_file", "")))
        duration = _duration(audio)
        start = cursor
        end = start + duration
        inputs.append(audio)
        filter_parts.append(
            f"[{input_index}:a]aresample=24000,aformat=sample_fmts=s16:channel_layouts=mono[a{input_index}]"
        )
        concat_labels.append(f"[a{input_index}]")
        input_index += 1
        timeline.append({
            **segment,
            "audio_file": str(audio.relative_to(root.resolve())),
            "start": round(start, 3),
            "end": round(end, 3),
            "measured_duration_seconds": round(duration, 3),
        })
        cursor = end
        if index < len(segments) - 1 and pause_ms:
            filter_parts.append(
                f"anullsrc=r=24000:cl=mono,atrim=duration={pause_ms / 1000:.3f},"
                f"asetpts=PTS-STARTPTS[s{index}]"
            )
            concat_labels.append(f"[s{index}]")
            cursor += pause_ms / 1000

    concat = "".join(concat_labels) + f"concat=n={len(concat_labels)}:v=0:a=1[out]"
    filter_parts.append(concat)
    command = [ffmpeg_bin, "-hide_banner", "-loglevel", "error", "-y"]
    for path in inputs:
        command.extend(["-i", str(path)])
    command.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[out]", "-c:a", "pcm_s16le", "-ar", "24000", "-ac", "1",
        str(output),
    ])
    subprocess.run(command, capture_output=True, text=True, check=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FFmpeg did not create the assembled voice track")
    actual_duration = _duration(output)
    if abs(actual_duration - cursor) > max(0.08, len(segments) * 0.01):
        raise RuntimeError(
            f"assembled audio duration mismatch: expected about {cursor:.3f}s, got {actual_duration:.3f}s"
        )
    return actual_duration, timeline


_WHISPER_MODEL_CACHE: dict[str, Any] = {}


def _align_with_faster_whisper(audio_path: Path, expected_text: str,
                               language: str, model_size: str) -> dict[str, Any]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Install faster-whisper to enable word timestamps") from exc
    if model_size not in _WHISPER_MODEL_CACHE:
        _WHISPER_MODEL_CACHE[model_size] = WhisperModel(
            model_size, device="cpu", compute_type="int8", cpu_threads=4
        )
    model = _WHISPER_MODEL_CACHE[model_size]
    segments, _info = model.transcribe(
        str(audio_path),
        language=language,
        word_timestamps=True,
        vad_filter=False,
        beam_size=1,
        condition_on_previous_text=False,
    )
    recognized_segments = list(segments)
    recognized_text = " ".join(segment.text for segment in recognized_segments)
    expected_norm, recognized_norm = _normalize(expected_text), _normalize(recognized_text)
    similarity = difflib.SequenceMatcher(None, expected_norm, recognized_norm).ratio()
    words = []
    for segment in recognized_segments:
        for word in segment.words or []:
            if word.start is None or word.end is None or word.end <= word.start:
                continue
            words.append({
                "word": word.word.strip(),
                "start": round(float(word.start), 3),
                "end": round(float(word.end), 3),
                "probability": round(float(word.probability), 4),
                "timing_source": "faster_whisper_word_timestamps",
            })
    if similarity < 0.82 or not words:
        return {
            "accepted": False,
            "transcript_similarity": round(similarity, 4),
            "recognized_text": recognized_text,
            "words": [],
            "reason": "transcript_mismatch_or_no_word_timestamps",
        }
    return {
        "accepted": True,
        "transcript_similarity": round(similarity, 4),
        "recognized_text": recognized_text,
        "words": words,
        "reason": None,
    }


def synchronize_voice(
    voice_manifest_path: str | Path,
    output_dir: str | Path,
    ffmpeg_bin: str = "ffmpeg",
    align_words: bool = True,
    whisper_model: str = "tiny",
    aligner: Any = None,
) -> dict[str, Any]:
    """Create one continuous voice WAV, final sentence SRT, and word timing JSON."""
    manifest_path = Path(voice_manifest_path).resolve()
    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)
    root = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    master = output / "voice_master.wav"
    actual_duration, timeline = _assemble(manifest, root, master, ffmpeg_bin)

    expected_text = " ".join(str(item.get("text", "")) for item in timeline)
    if align_words:
        alignment = (aligner or _align_with_faster_whisper)(
            master, expected_text, manifest["language"], whisper_model
        )
    else:
        alignment = {"accepted": False, "transcript_similarity": None,
                     "recognized_text": "", "words": [],
                     "reason": "word_alignment_disabled"}

    if alignment["accepted"]:
        word_cues = alignment["words"]
        word_timing_source = "faster_whisper_word_timestamps"
    else:
        original_cues_path = root / "word_cues.json"
        original_cues = json.loads(original_cues_path.read_text(encoding="utf-8"))
        word_cues = original_cues.get("cues", [])
        word_timing_source = "estimated_proportional_within_measured_utterances"

    subtitle_path = root / "subtitles.srt"
    if subtitle_path.is_file():
        shutil.copy2(subtitle_path, output / "subtitles.srt")
    else:
        raise FileNotFoundError("sentence-level subtitles.srt missing beside voice manifest")

    result = {
        "title": manifest.get("title", ""),
        "language": manifest["language"],
        "voice_master": master.name,
        "sample_rate_hz": 24000,
        "measured_audio_duration_seconds": round(actual_duration, 3),
        "segment_count": len(timeline),
        "pause_ms": manifest.get("pause_ms", 220),
        "word_alignment_accepted": bool(alignment["accepted"]),
        "word_timing_source": word_timing_source,
        "transcript_similarity": alignment["transcript_similarity"],
        "recognized_text": alignment["recognized_text"],
        "alignment_warning": alignment["reason"],
        "segments": timeline,
        "word_cues": word_cues,
    }
    (output / "word_cues.json").write_text(
        json.dumps({"timing_source": word_timing_source, "cues": word_cues},
                   ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (output / "audio_sync_manifest.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice-manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--ffmpeg-bin", default="ffmpeg")
    parser.add_argument("--whisper-model", default="tiny")
    parser.add_argument("--skip-word-alignment", action="store_true")
    args = parser.parse_args()
    result = synchronize_voice(
        args.voice_manifest, args.output_dir, args.ffmpeg_bin,
        align_words=not args.skip_word_alignment,
        whisper_model=args.whisper_model,
    )
    print(
        f"PASS: assembled {result['segment_count']} segments into "
        f"{result['measured_audio_duration_seconds']}s voice track; "
        f"word alignment: {result['word_timing_source']}"
    )


if __name__ == "__main__":
    main()
