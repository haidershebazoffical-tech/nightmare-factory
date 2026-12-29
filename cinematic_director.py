"""Cinematic shot director for blocky 3D horror shorts.

The planner creates executable shot briefs, not rendered footage. If measured
voice timings are supplied they are authoritative; otherwise timing is an
explicit estimate from narration word count.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SHOT_DIRECTIONS = [
    ("establishing_wide", "wide", "slow_dolly_in", "Reveal the location and establish geography.", "environment"),
    ("character_medium", "medium", "lateral_track", "Show the protagonist performing one readable physical action.", "protagonist"),
    ("detail_insert", "insert", "rack_focus", "Show a story-critical object in the foreground; keep hands and object interaction clear.", "prop"),
    ("over_shoulder", "over_shoulder", "creeping_push", "Frame what the protagonist sees; preserve screen direction.", "protagonist"),
    ("reaction_close", "close", "subtle_handheld", "Hold on a readable facial reaction; no dialogue mouth motion unless speaking.", "protagonist"),
    ("environment_cutaway", "wide_detail", "slow_pan", "Show a changing environmental clue that advances the story.", "environment"),
    ("entity_hint", "low_medium", "slow_dolly_in", "Reveal only part of the threat; preserve suspense and silhouette continuity.", "entity"),
    ("payoff_two_plane", "medium_wide", "pull_back", "Deliver a clear visual payoff with protagonist and threat in separate depth planes.", "both"),
]

ACTION_BEATS = [
    "The hallway light flickers once, then steadies.",
    "The protagonist stops mid-step and turns toward the sound.",
    "A nearby object moves without being touched.",
    "The protagonist checks the room before moving closer.",
    "A shadow crosses the wall in the wrong direction.",
    "The camera reveals a new clue in the background.",
    "The threat appears briefly at the edge of frame.",
    "The protagonist reacts as the danger becomes undeniable.",
]

LIGHTING = ["cold moonlight with warm practical lamp", "flickering fluorescent spill", "deep blue night shadows", "narrow flashlight beam"]
EMOTIONS = ["uneasy", "curious", "worried", "afraid", "shocked", "panicked"]


def _words(text: str) -> list[str]:
    return re.findall(r"\S+", text.strip())


def _scene_timing(scene: dict, index: int, cursor: float, voice_timings: dict | None,
                  words_per_second: float) -> tuple[float, float, str]:
    key = str(scene.get("scene", scene.get("scene_number", index)))
    supplied = (voice_timings or {}).get(key)
    if supplied:
        start, end = float(supplied["start"]), float(supplied["end"])
        return start, end, "measured_voice"
    narration = str(scene.get("narration", ""))
    duration = max(4.0, len(_words(narration)) / words_per_second)
    return cursor, cursor + duration, "estimated_from_words"


def build_cinematic_manifest(story: dict, cuts_per_scene: int = 8,
                             voice_timings: dict | None = None,
                             words_per_second: float = 2.6) -> dict:
    scenes = story.get("scenes")
    language = story.get("language")
    if language not in {"it", "en", "de", "hi"}:
        raise ValueError("story language must be it, en, de or hi")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("story must contain scenes")
    if cuts_per_scene < 2 or words_per_second <= 0:
        raise ValueError("cuts_per_scene must be >= 2 and words_per_second positive")

    shots = []
    cursor = 0.0
    for scene_index, scene in enumerate(scenes, 1):
        narration = str(scene.get("narration", "")).strip()
        visual = str(scene.get("visual_prompt", "")).strip()
        if not narration or not visual:
            raise ValueError(f"scene {scene_index} is missing narration or visual_prompt")
        start, end, timing_source = _scene_timing(
            scene, scene_index, cursor, voice_timings, words_per_second
        )
        if end <= start:
            raise ValueError(f"scene {scene_index} has invalid voice timing")
        span = end - start
        # The sentence is spoken once across the scene, never repeated on every cut.
        for cut_index in range(cuts_per_scene):
            cut_start = start + span * cut_index / cuts_per_scene
            cut_end = start + span * (cut_index + 1) / cuts_per_scene
            direction = SHOT_DIRECTIONS[(cut_index + scene_index - 1) % len(SHOT_DIRECTIONS)]
            action = ACTION_BEATS[(cut_index + scene_index - 1) % len(ACTION_BEATS)]
            scene_action = str(scene.get("character_action", "")).strip()
            scene_sound = scene.get("sound_cues", scene.get("sound_cue"))
            if isinstance(scene_sound, list):
                sound_cue = scene_sound[cut_index % len(scene_sound)] if scene_sound else "low room tone"
            elif scene_sound:
                sound_cue = str(scene_sound)
            else:
                sound_cue = ["low room tone", "single distant impact", "phone vibration", "short tension riser"][cut_index % 4]
            shot = {
                "shot_id": f"{language}-s{scene_index:02d}-c{cut_index + 1:02d}",
                "scene_id": scene.get("scene", scene.get("scene_number", scene_index)),
                "start": round(cut_start, 3),
                "end": round(cut_end, 3),
                "duration_seconds": round(cut_end - cut_start, 3),
                "timing_source": timing_source,
                "narration": narration if cut_index == 0 else "",
                "voice_scene_ref": f"{language}-scene-{scene_index:02d}",
                "visual_prompt": visual,
                "shot_type": direction[0],
                "camera": scene.get("camera", direction[1]) if cut_index == 0 else direction[1],
                "camera_motion": scene.get("camera_motion", direction[2]) if cut_index == 0 else direction[2],
                "camera_instruction": direction[3],
                "subject": direction[4],
                "character_action": scene_action or action,
                "emotion": scene.get("emotion", EMOTIONS[min(cut_index, len(EMOTIONS) - 1)]),
                "environment_action": scene.get("environment_action", "Keep the same room layout, prop positions and screen direction within this scene."),
                "lighting": scene.get("lighting", LIGHTING[(scene_index + cut_index - 2) % len(LIGHTING)]),
                "sound_cue": sound_cue,
                "continuity_id": scene.get("continuity_id", f"{language}-scene-{scene_index:02d}"),
                "character_lock": scene.get("character_lock", "Keep the same blocky protagonist avatar, face, hair, outfit, body proportions and colors in every shot."),
                "style_lock": "Polished Roblox-like 3D machinima; fully modeled blocky characters and environments; readable physical animation; no slideshow, no 2D illustration, no photoreal humans.",
                "negative_rules": ["no floating props", "no duplicated characters", "no clipping through floor or furniture", "no unexplained teleporting", "no camera jump that breaks screen direction"],
            }
            shots.append(shot)
        cursor = end

    duration = round(max(float(s["end"]) for s in shots), 3)
    return {
        "title": story.get("title", "Untitled"),
        "language": language,
        "format": story.get("format", "vertical_9_16"),
        "fps": int(story.get("fps", 30)),
        "duration_seconds": duration,
        "shot_count": len(shots),
        "cuts_per_scene": cuts_per_scene,
        "timing_mode": "measured_voice" if voice_timings else "estimated_voice_until_audio_analysis",
        "voice_first": True,
        "shots": shots,
        "production_note": "Director manifest only. Rendered video and real word-level subtitle timestamps are not produced by this planner.",
    }


def validate_cinematic_manifest(manifest: dict) -> list[str]:
    errors = []
    shots = manifest.get("shots", [])
    if not shots:
        return ["no shots"]
    if len(shots) != manifest.get("shot_count"):
        errors.append("shot_count does not match shots array")
    ids = [s.get("shot_id") for s in shots]
    if len(ids) != len(set(ids)):
        errors.append("duplicate shot IDs")
    cursor = 0.0
    camera_types, motions = set(), set()
    for i, shot in enumerate(shots, 1):
        start, end = float(shot["start"]), float(shot["end"])
        if abs(start - cursor) > 0.01:
            errors.append(f"timeline gap/overlap at shot {i}")
        if end <= start:
            errors.append(f"non-positive shot duration at shot {i}")
        if not shot.get("continuity_id") or not shot.get("character_lock"):
            errors.append(f"missing continuity lock at shot {i}")
        if not shot.get("character_action") or not shot.get("camera_instruction"):
            errors.append(f"missing executable direction at shot {i}")
        camera_types.add(shot.get("camera"))
        motions.add(shot.get("camera_motion"))
        cursor = end
    if abs(cursor - float(manifest.get("duration_seconds", 0))) > 0.01:
        errors.append("manifest duration does not match shot timeline")
    if len(camera_types) < 4 or len(motions) < 4:
        errors.append("insufficient camera or motion variety")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--story", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--cuts-per-scene", type=int, default=8)
    parser.add_argument("--voice-timings")
    args = parser.parse_args()
    story = json.loads(Path(args.story).read_text(encoding="utf-8"))
    timings = json.loads(Path(args.voice_timings).read_text(encoding="utf-8")) if args.voice_timings else None
    manifest = build_cinematic_manifest(story, args.cuts_per_scene, timings)
    errors = validate_cinematic_manifest(manifest)
    if errors:
        raise SystemExit("CINEMATIC MANIFEST FAILED: " + "; ".join(errors))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PASS: {manifest['shot_count']} shots / {manifest['duration_seconds']}s / {manifest['timing_mode']} -> {target}")


if __name__ == "__main__":
    main()
