"""Build deterministic multi-shot manifests from long-form story JSON.

This plans edits and continuity; it does not generate footage or invent narration.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

CAMERA_PATTERNS = (
    ("wide_establishing", "slow_dolly_in"),
    ("medium_character", "subtle_handheld"),
    ("closeup_detail", "rack_focus"),
    ("over_shoulder", "slow_dolly_in"),
    ("low_entity_reveal", "creeping_push"),
    ("reaction_closeup", "subtle_handheld"),
)


def build_shot_manifest(story: dict, shot_seconds: float = 5.0) -> dict:
    if shot_seconds <= 0:
        raise ValueError("shot_seconds must be positive")
    scenes = story.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("story must contain a non-empty scenes list")

    language = story.get("language")
    if language not in {"it", "en", "de", "hi"}:
        raise ValueError("story language must be it, en, de or hi")

    shots = []
    expected_start = 0.0
    for scene_index, scene in enumerate(scenes, 1):
        try:
            start = float(scene["start"])
            end = float(scene["end"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"scene {scene_index} has invalid timing") from exc
        if start < 0 or end <= start:
            raise ValueError(f"scene {scene_index} has invalid time range")
        if abs(start - expected_start) > 0.001:
            raise ValueError(f"timeline gap/overlap before scene {scene_index}")
        prompt = str(scene.get("visual_prompt", "")).strip()
        narration = str(scene.get("narration", "")).strip()
        if not prompt or not narration:
            raise ValueError(f"scene {scene_index} is missing visual prompt or narration")

        cursor = start
        local_shot = 0
        while cursor < end - 0.001:
            local_shot += 1
            shot_end = min(end, cursor + shot_seconds)
            camera, movement = CAMERA_PATTERNS[(scene_index + local_shot - 2) % len(CAMERA_PATTERNS)]
            shots.append({
                "shot_id": f"{language}-sc{scene_index:02d}-sh{local_shot:02d}",
                "scene_id": scene.get("scene", scene.get("scene_number", scene_index)),
                "start": round(cursor, 3),
                "end": round(shot_end, 3),
                "duration_seconds": round(shot_end - cursor, 3),
                "visual_prompt": prompt,
                "narration": narration,
                "camera": camera,
                "camera_motion": movement,
                "continuity_id": f"{language}-scene-{scene_index:02d}",
                "language": language,
            })
            cursor = shot_end
        expected_start = end

    duration = round(expected_start, 3)
    return {
        "title": story.get("title", "Untitled horror story"),
        "language": language,
        "duration_seconds": duration,
        "shot_count": len(shots),
        "shot_seconds_target": shot_seconds,
        "shots": shots,
        "production_note": "Shot plan only; no footage has been rendered.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--shot-seconds", type=float, default=5.0)
    args = parser.parse_args()
    story = json.loads(Path(args.story).read_text(encoding="utf-8"))
    result = build_shot_manifest(story, args.shot_seconds)
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Planned {result['shot_count']} shots across {result['duration_seconds']} seconds: {destination}")


if __name__ == "__main__":
    main()
