"""Offline, license-gated Piper and Kokoro TTS adapters for screenplay utterances.

Audio is synthesized one utterance at a time. Segment durations are measured
from WAV files; word boundaries inside each segment remain estimates until a
forced aligner is connected.
"""
from __future__ import annotations

import argparse
import array
import json
import os
import re
import subprocess
import wave
from pathlib import Path
from typing import Any


SUPPORTED_LANGUAGES = {"it", "en", "de", "hi"}
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def _wav_duration(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as wav:
            frames, rate = wav.getnframes(), wav.getframerate()
            if frames <= 0 or rate <= 0:
                raise ValueError("empty or invalid WAV")
            return frames / rate
    except (wave.Error, EOFError) as exc:
        raise ValueError(f"TTS output is not a valid WAV: {path.name}") from exc


def _timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def _words(text: str) -> list[str]:
    return re.findall(r"\S+", text.strip())


def _word_estimates(text: str, start: float, duration: float) -> list[dict[str, Any]]:
    words = _words(text)
    if not words:
        return []
    weights = [max(1, len(word.strip(".,!?;:—-"))) for word in words]
    total = sum(weights)
    cursor = start
    result = []
    for word, weight in zip(words, weights):
        end = cursor + duration * weight / total
        result.append({
            "word": word,
            "start": round(cursor, 3),
            "end": round(end, 3),
            "timing_source": "estimated_proportional_within_measured_utterance",
        })
        cursor = end
    return result


def _utterances(screenplay: dict[str, Any]) -> list[dict[str, str]]:
    language = screenplay.get("language")
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("unsupported screenplay language")
    scenes = screenplay.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("screenplay has no scenes")
    items = []
    for scene_index, scene in enumerate(scenes, start=1):
        scene_id = str(scene.get("scene_id", f"scene-{scene_index:02d}"))
        if not SAFE_ID.fullmatch(scene_id):
            raise ValueError(f"unsafe scene id: {scene_id!r}")
        narration = str(scene.get("narration", "")).strip()
        if narration:
            items.append({
                "scene_id": scene_id, "kind": "narration",
                "speaker": "Narrator", "text": narration,
            })
        for dialogue_index, line in enumerate(scene.get("dialogue", []), start=1):
            text = str(line.get("text", "")).strip()
            speaker = str(line.get("speaker", "Character")).strip() or "Character"
            if text:
                items.append({
                    "scene_id": scene_id, "kind": "dialogue",
                    "speaker": speaker, "text": text,
                })
    if not items:
        raise ValueError("screenplay contains no spoken text")
    return items


def _voice_for(voice_config: dict[str, Any], language: str, speaker: str,
               kind: str) -> dict[str, Any]:
    languages = voice_config.get("languages", {})
    config = languages.get(language)
    if not isinstance(config, dict):
        raise ValueError(f"no voice configuration for language {language}")
    key = "narrator" if kind == "narration" else "speakers"
    selected = config.get(key)
    if kind == "dialogue":
        if isinstance(selected, dict):
            selected = selected.get(speaker, selected.get("default"))
        if selected is None:
            selected = config.get("dialogue")
    if not isinstance(selected, dict):
        raise ValueError(f"no {kind} voice configured for {language}/{speaker}")
    provider = selected.get("provider", "piper")
    if provider not in {"piper", "kokoro"}:
        raise ValueError(f"unsupported TTS provider: {provider}")
    if selected.get("commercial_status") != "approved":
        raise ValueError(
            f"voice for {language}/{speaker} is not approved for commercial publishing"
        )
    license_name = str(selected.get("dataset_license", "")).strip()
    allowed_licenses = {"CC0", "CC-BY-4.0", "Apache-2.0", "Public Domain"}
    if not selected.get("license_reviewed") or license_name not in allowed_licenses:
        raise ValueError(f"voice for {language}/{speaker} has no reviewed permissive dataset license")
    rights_url = str(selected.get("rights_reference_url", ""))
    if not rights_url.startswith("https://"):
        raise ValueError(f"voice for {language}/{speaker} needs a rights reference URL")
    card = selected.get("model_card")
    if not card:
        raise ValueError(f"voice for {language}/{speaker} needs a model_card")
    card_path = Path(card).expanduser()
    if not card_path.is_file():
        raise FileNotFoundError(f"MODEL_CARD missing for {language}/{speaker}")
    card_text = card_path.read_text(encoding="utf-8").casefold()
    if license_name.casefold() not in card_text:
        raise ValueError(f"MODEL_CARD license does not match configured {license_name}")
    attribution = selected.get("attribution", "")
    if license_name == "CC-BY-4.0" and not attribution:
        raise ValueError(f"CC-BY voice for {language}/{speaker} needs attribution metadata")
    if provider == "piper":
        model = selected.get("model_path")
        if not model:
            raise ValueError(f"Piper voice for {language}/{speaker} needs model_path")
        model_path = Path(model).expanduser()
        if not model_path.is_file():
            raise FileNotFoundError(f"Piper model missing for {language}/{speaker}")
    else:
        if not selected.get("voice_id") or not selected.get("lang_code"):
            raise ValueError(f"Kokoro voice for {language}/{speaker} needs voice_id and lang_code")
        model_path = None
    return {"provider": provider,
            "model_path": str(model_path) if model_path else None,
            "model_card": str(card_path),
            "voice_id": selected.get("voice_id"),
            "lang_code": selected.get("lang_code"),
            "attribution": attribution, "dataset_license": license_name,
            "rights_reference_url": rights_url}


def synthesize_screenplay(
    screenplay: dict[str, Any],
    voice_config: dict[str, Any],
    output_dir: str | Path,
    piper_bin: str = "piper",
    pause_ms: int = 220,
) -> dict[str, Any]:
    """Synthesize each utterance, measure its WAV duration, and write subtitle assets."""
    if not 0 <= pause_ms <= 2000:
        raise ValueError("pause_ms must be between 0 and 2000")
    language = screenplay.get("language")
    utterances = _utterances(screenplay)
    target = Path(output_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    segment_dir = target / "segments"
    segment_dir.mkdir(exist_ok=True)

    manifest_segments = []
    srt_lines = []
    word_cues = []
    kokoro_pipelines = {}
    cursor = 0.0
    for index, item in enumerate(utterances, start=1):
        voice = _voice_for(voice_config, language, item["speaker"], item["kind"])
        audio_path = segment_dir / f"{index:04d}-{item['scene_id']}-{item['kind']}.wav"
        if voice["provider"] == "piper":
            command = [
                piper_bin, "--model", voice["model_path"],
                "--output_file", str(audio_path),
            ]
            subprocess.run(
                command, input=item["text"], text=True,
                capture_output=True, check=True,
            )
        else:
            _synthesize_kokoro(item["text"], voice, audio_path, kokoro_pipelines)
        if not audio_path.is_file() or audio_path.stat().st_size == 0:
            raise RuntimeError(f"TTS provider did not create audio for utterance {index}")
        duration = _wav_duration(audio_path)
        start, end = cursor, cursor + duration
        caption = item["text"] if item["kind"] == "narration" else f'{item["speaker"]}: {item["text"]}'
        srt_lines.extend([
            str(index),
            f"{_timestamp(start)} --> {_timestamp(end)}",
            caption,
            "",
        ])
        # Speaker labels are display metadata, not spoken words. Keep them out
        # of word cues so ASR alignment compares only the actual utterance.
        word_cues.extend(_word_estimates(item["text"], start, duration))
        manifest_segments.append({
            **item,
            "audio_file": str(audio_path.relative_to(target)),
            "start": round(start, 3),
            "end": round(end, 3),
            "measured_duration_seconds": round(duration, 3),
            "sample_rate_hz": _sample_rate(audio_path),
            "voice_provider": voice["provider"],
            "voice_model": Path(voice["model_path"]).name if voice["model_path"] else voice["voice_id"],
            "voice_model_card": Path(voice["model_card"]).name,
            "voice_attribution": voice["attribution"],
            "dataset_license": voice["dataset_license"],
            "rights_reference_url": voice["rights_reference_url"],
            "duration_source": "measured_from_wav",
        })
        cursor = end + pause_ms / 1000

    actual_duration = round(max(0.0, cursor - pause_ms / 1000), 3)
    target_ok = 240 <= actual_duration <= 300
    result = {
        "title": screenplay.get("title", ""),
        "language": language,
        "source_url": screenplay.get("source_url", ""),
        "inspiration_credit": screenplay.get("inspiration_credit"),
        "segment_count": len(manifest_segments),
        "measured_audio_duration_seconds": actual_duration,
        "screenplay_estimated_duration_seconds": screenplay.get("estimated_duration_seconds"),
        "duration_in_target_range": target_ok,
        "timing_mode": "utterance_durations_measured_word_boundaries_estimated",
        "word_alignment": "estimated; forced alignment not yet implemented",
        "pause_ms": pause_ms,
        "segments": manifest_segments,
        "warnings": [] if target_ok else ["Measured audio duration is outside the 240-300 second target."],
    }
    (target / "voice_manifest.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (target / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    (target / "word_cues.json").write_text(
        json.dumps({"timing_source": "estimated_within_measured_utterances",
                    "cues": word_cues}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return result



def _synthesize_kokoro(text: str, voice: dict[str, Any], output_path: Path,
                       pipelines: dict[tuple[str, str], Any]) -> None:
    """Generate one Kokoro utterance and write mono 24 kHz PCM WAV."""
    key = (voice["lang_code"], voice["voice_id"])
    if key not in pipelines:
        os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
        try:
            from kokoro import KPipeline
        except ImportError as exc:
            raise RuntimeError("Kokoro provider selected; install the 'kokoro' package first") from exc
        pipelines[key] = KPipeline(
            lang_code=voice["lang_code"], repo_id="hexgrad/Kokoro-82M"
        )
    samples = array.array("h")
    for _graphemes, _phonemes, audio in pipelines[key](text, voice=voice["voice_id"]):
        if hasattr(audio, "detach"):
            audio = audio.detach().cpu().numpy()
        if hasattr(audio, "reshape"):
            audio = audio.reshape(-1)
        if hasattr(audio, "tolist"):
            audio = audio.tolist()
        if not isinstance(audio, (list, tuple)):
            audio = [audio]
        for value in audio:
            clipped = max(-1.0, min(1.0, float(value)))
            samples.append(int(clipped * 32767))
    if not samples:
        raise RuntimeError("Kokoro returned no audio samples")
    with wave.open(str(output_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(24000)
        wav.writeframes(samples.tobytes())


def _sample_rate(path: Path) -> int:
    with wave.open(str(path), "rb") as wav:
        return wav.getframerate()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenplay", required=True)
    parser.add_argument("--voices", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--piper-bin", default="piper")
    parser.add_argument("--pause-ms", type=int, default=220)
    args = parser.parse_args()
    screenplay = json.loads(Path(args.screenplay).read_text(encoding="utf-8"))
    voices = json.loads(Path(args.voices).read_text(encoding="utf-8"))
    result = synthesize_screenplay(
        screenplay, voices, args.output_dir, args.piper_bin, args.pause_ms
    )
    print(
        f"PASS: {result['segment_count']} audio segments / "
        f"{result['measured_audio_duration_seconds']}s measured -> {args.output_dir}"
    )
    if not result["duration_in_target_range"]:
        raise SystemExit("Audio was generated, but measured duration misses the 4-5 minute target.")


if __name__ == "__main__":
    main()
