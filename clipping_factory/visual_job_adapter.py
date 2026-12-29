"""Build a renderer-neutral visual job from a measured episode manifest.

This adapter joins the existing voice-first episode pipeline to the cinematic
shot planner. It creates a timed render plan; it does not render or publish.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from cinematic_director import build_cinematic_manifest, validate_cinematic_manifest


def build_visual_job(
    episode: dict[str, Any],
    word_cues: list[dict[str, Any]] | None = None,
    cuts_per_scene: int = 8,
    fps: int = 24,
) -> dict[str, Any]:
    language = episode.get("language")
    if language not in {"it", "en", "de", "hi"}:
        raise ValueError("episode language must be it, en, de or hi")
    scenes = episode.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("episode must contain measured scenes")
    measured_duration = float(episode.get("measured_duration_seconds", 0))
    if not 240 <= measured_duration <= 300:
        raise ValueError("episode measured duration must be within 240-300 seconds")
    if fps < 12 or fps > 60:
        raise ValueError("fps must be between 12 and 60")

    raw_scenes = []
    seen_scene_numbers = set()
    for index, scene in enumerate(scenes, start=1):
        scene_number = int(scene.get("scene_number", index))
        if scene_number in seen_scene_numbers:
            raise ValueError("episode contains duplicate scene numbers")
        seen_scene_numbers.add(scene_number)
        start = scene.get("measured_start")
        end = scene.get("measured_end")
        if start is None or end is None:
            raise ValueError(f"scene {scene_number} is missing measured voice timing")
        start, end = float(start), float(end)
        if start < 0 or end <= start:
            raise ValueError(f"scene {scene_number} has invalid measured timing")
        raw_scenes.append((scene_number, scene, start, end))

    # TTS inserts short silences between utterances and scenes. Hold the final
    # shot of each scene across that measured pause so the render timeline stays
    # continuous without shifting any spoken word cue.
    timings: dict[str, dict[str, float]] = {}
    normalized_scenes = []
    expected_start = 0.0
    for index, (scene_number, scene, start, spoken_end) in enumerate(raw_scenes):
        if abs(start - expected_start) > 0.05:
            raise ValueError(
                f"scene {scene_number} starts at {start:.3f}s; expected {expected_start:.3f}s"
            )
        next_start = (
            raw_scenes[index + 1][2]
            if index + 1 < len(raw_scenes)
            else measured_duration
        )
        if next_start < spoken_end - 0.02:
            raise ValueError(f"scene {scene_number} overlaps the next measured scene")
        if next_start - spoken_end > 1.0:
            raise ValueError(
                f"scene timing does not cover measured audio duration near scene {scene_number}"
            )
        if next_start <= start:
            raise ValueError(f"scene {scene_number} has no renderable duration")
        timings[str(scene_number)] = {"start": start, "end": next_start}
        normalized_scenes.append({
            **scene,
            "scene": scene_number,
            "start": start,
            "end": next_start,
        })
        expected_start = next_start

    if abs(expected_start - measured_duration) > 0.1:
        raise ValueError("scene timing does not cover the measured episode duration")

    story = {
        "title": episode.get("title", "Untitled horror episode"),
        "language": language,
        "format": episode.get("format", "youtube_longform_16_9"),
        "fps": fps,
        "scenes": normalized_scenes,
    }
    manifest = build_cinematic_manifest(
        story,
        cuts_per_scene=cuts_per_scene,
        voice_timings=timings,
    )
    manifest["fps"] = fps
    manifest["render_target"] = {
        "format": story["format"],
        "aspect_ratio": "16:9" if story["format"] == "youtube_longform_16_9" else "9:16",
        "fps": fps,
        "duration_seconds": measured_duration,
    }
    manifest["audio"] = {
        "master": episode.get("voice_master"),
        "subtitles": episode.get("subtitles"),
        "word_cues": episode.get("word_cues"),
        "word_cues_embedded": word_cues is not None,
        "measured_duration_seconds": measured_duration,
        "word_timing_source": episode.get("word_timing_source", "not supplied"),
    }
    manifest["word_cues"] = word_cues or []
    manifest["source_footage_downloaded"] = bool(
        episode.get("source_footage_downloaded", False)
    )
    manifest["published"] = False
    errors = validate_visual_job(manifest)
    if errors:
        raise ValueError("visual job validation failed: " + "; ".join(errors))
    return manifest


def validate_visual_job(manifest: dict[str, Any]) -> list[str]:
    errors = validate_cinematic_manifest(manifest)
    duration = float(manifest.get("duration_seconds", 0))
    render_target = manifest.get("render_target", {})
    if render_target.get("format") != manifest.get("format"):
        errors.append("render target format does not match manifest format")
    if render_target.get("fps") != manifest.get("fps"):
        errors.append("render target FPS does not match manifest FPS")
    if abs(float(render_target.get("duration_seconds", 0)) - duration) > 0.1:
        errors.append("render target duration does not match shot timeline")
    if manifest.get("timing_mode") != "measured_voice":
        errors.append("production visual jobs must use measured voice timing")
    if len(manifest.get("shots", [])) != int(manifest.get("shot_count", 0)):
        errors.append("shot count mismatch")
    for cue in manifest.get("word_cues", []):
        try:
            start, end = float(cue["start"]), float(cue["end"])
        except (KeyError, TypeError, ValueError):
            errors.append("word cue has invalid start/end")
            continue
        if start < 0 or end <= start or end > duration + 0.1:
            errors.append("word cue falls outside measured episode duration")
            break
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode-manifest", required=True)
    parser.add_argument("--word-cues")
    parser.add_argument("--output", required=True)
    parser.add_argument("--cuts-per-scene", type=int, default=8)
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()
    episode = json.loads(Path(args.episode_manifest).read_text(encoding="utf-8"))
    cues = None
    if args.word_cues:
        raw = json.loads(Path(args.word_cues).read_text(encoding="utf-8"))
        cues = raw.get("cues", raw) if isinstance(raw, dict) else raw
    job = build_visual_job(episode, cues, args.cuts_per_scene, args.fps)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"PASS: {job['shot_count']} shots / {job['duration_seconds']}s / "
        f"{job['format']} / {job['fps']}fps -> {output}"
    )


if __name__ == "__main__":
    main()
