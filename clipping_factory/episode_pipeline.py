"""End-to-end original horror episode pipeline: screenplay -> TTS -> synced master audio.

This module orchestrates existing stages. It does not download source footage,
render 3D video, add music/SFX, or publish to social platforms.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from clipping_factory.discovery import VideoCandidate, validate_candidate
from clipping_factory.horror_story_director import build_screenplay, validate_screenplay
from clipping_factory.voice_engine import synthesize_screenplay
from clipping_factory.audio_sync import synchronize_voice


def run_episode_pipeline(
    candidate_data: dict[str, Any],
    language: str,
    voice_config: dict[str, Any],
    output_dir: str | Path,
    variation_seed: str = "pilot-001",
    pause_ms: int = 220,
    ffmpeg_bin: str = "ffmpeg",
    whisper_model: str = "tiny",
    align_words: bool = True,
    require_target_duration: bool = True,
) -> dict[str, Any]:
    """Build and synthesize one complete 18-scene long-form episode."""
    candidate = VideoCandidate(**candidate_data)
    validate_candidate(candidate)
    screenplay = build_screenplay(candidate, language, variation_seed=variation_seed)
    screenplay_errors = validate_screenplay(screenplay)
    if screenplay_errors:
        raise ValueError("screenplay validation failed: " + "; ".join(screenplay_errors))

    root = Path(output_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    screenplay_path = root / "screenplay.json"
    screenplay_path.write_text(
        json.dumps(screenplay, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    voice_dir = root / "voice"
    voice = synthesize_screenplay(
        screenplay, voice_config, voice_dir, pause_ms=pause_ms
    )
    sync_dir = root / "audio"
    synced = synchronize_voice(
        voice_dir / "voice_manifest.json",
        sync_dir,
        ffmpeg_bin=ffmpeg_bin,
        align_words=align_words,
        whisper_model=whisper_model,
    )

    expected_scene_ids = [scene["scene_id"] for scene in screenplay["scenes"]]
    scene_segments: dict[str, list[dict[str, Any]]] = {
        scene_id: [] for scene_id in expected_scene_ids
    }
    for segment in synced["segments"]:
        scene_id = segment["scene_id"]
        if scene_id not in scene_segments:
            raise ValueError(f"audio contains an unknown scene id: {scene_id}")
        scene_segments[scene_id].append(segment)

    measured_scenes = []
    for scene in screenplay["scenes"]:
        segments = scene_segments[scene["scene_id"]]
        if len(segments) != 2 or [item["kind"] for item in segments] != ["narration", "dialogue"]:
            raise ValueError(f"{scene['scene_id']} must have narration and dialogue audio")
        measured_scenes.append({
            **scene,
            "measured_start": segments[0]["start"],
            "measured_end": segments[-1]["end"],
            "measured_duration_seconds": round(
                segments[-1]["end"] - segments[0]["start"], 3
            ),
            "timing_source": "measured_from_tts_audio",
        })

    actual_duration = float(synced["measured_audio_duration_seconds"])
    duration_ok = 240 <= actual_duration <= 300
    if require_target_duration and not duration_ok:
        raise ValueError(
            f"measured full-episode audio is {actual_duration:.3f}s; "
            "target is 240-300s. No production pass granted."
        )

    result = {
        "title": screenplay["title"],
        "language": language,
        "variation_seed": variation_seed,
        "source_metadata_only": {
            "url": candidate.url,
            "title": candidate.title,
            "creator": candidate.creator,
            "handle": candidate.handle,
        },
        "source_footage_downloaded": False,
        "inspiration_credit": screenplay["inspiration_credit"],
        "originality_note": screenplay["originality_note"],
        "format": screenplay["format"],
        "scene_count": len(measured_scenes),
        "audio_segment_count": voice["segment_count"],
        "estimated_duration_seconds": screenplay["estimated_duration_seconds"],
        "measured_duration_seconds": round(actual_duration, 3),
        "measured_duration_in_target_range": duration_ok,
        "word_alignment_accepted": synced["word_alignment_accepted"],
        "word_timing_source": synced["word_timing_source"],
        "transcript_similarity": synced["transcript_similarity"],
        "voice_master": "audio/voice_master.wav",
        "subtitles": "audio/subtitles.srt",
        "word_cues": "audio/word_cues.json",
        "audio_sync_manifest": "audio/audio_sync_manifest.json",
        "screenplay": "screenplay.json",
        "scenes": measured_scenes,
        "warnings": (
            [] if duration_ok else
            ["Measured audio duration is outside the 240-300 second long-form target."]
        ) + (
            [] if synced["word_alignment_accepted"] else
            [f"Word-level alignment not accepted: {synced['alignment_warning']}"]
        ),
        "video_rendered": False,
        "music_and_sound_design_added": False,
        "published": False,
    }
    manifest_path = root / "episode_manifest.json"
    manifest_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, help="JSON metadata only; no source media is downloaded")
    parser.add_argument("--language", choices=("it", "en", "de", "hi"), required=True)
    parser.add_argument("--voices", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--seed", default="pilot-001")
    parser.add_argument("--pause-ms", type=int, default=220)
    parser.add_argument("--ffmpeg-bin", default="ffmpeg")
    parser.add_argument("--whisper-model", default="tiny")
    parser.add_argument("--skip-word-alignment", action="store_true")
    parser.add_argument("--allow-duration-mismatch", action="store_true")
    args = parser.parse_args()
    candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    voices = json.loads(Path(args.voices).read_text(encoding="utf-8"))
    result = run_episode_pipeline(
        candidate, args.language, voices, args.output_dir,
        variation_seed=args.seed, pause_ms=args.pause_ms,
        ffmpeg_bin=args.ffmpeg_bin, whisper_model=args.whisper_model,
        align_words=not args.skip_word_alignment,
        require_target_duration=not args.allow_duration_mismatch,
    )
    print(
        f"PASS: {result['scene_count']} scenes / {result['audio_segment_count']} utterances / "
        f"{result['measured_duration_seconds']}s measured audio -> {args.output_dir}"
    )
    print(
        f"Word alignment: {result['word_timing_source']} "
        f"(accepted={result['word_alignment_accepted']})"
    )


if __name__ == "__main__":
    main()
