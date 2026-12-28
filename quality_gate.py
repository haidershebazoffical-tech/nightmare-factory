"""Validate a story shot plan and rendered frame sequences before assembly."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def validate_manifest(manifest: dict, min_duration: float = 0.0) -> list[str]:
    errors = []
    shots = manifest.get("shots")
    if not isinstance(shots, list) or not shots:
        return ["manifest has no shots"]
    if manifest.get("language") not in {"it", "en", "de", "hi"}:
        errors.append("unsupported or missing language")
    duration = float(manifest.get("duration_seconds", 0))
    if duration < min_duration:
        errors.append(f"duration {duration:g}s is below required {min_duration:g}s")
    ids = [shot.get("shot_id") for shot in shots]
    if None in ids or len(set(ids)) != len(ids):
        errors.append("shot IDs are missing or duplicated")

    cursor = 0.0
    cameras = set()
    motions = set()
    for index, shot in enumerate(shots, 1):
        try:
            start, end = float(shot["start"]), float(shot["end"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"shot {index} has invalid timing")
            continue
        if abs(start - cursor) > 0.001:
            errors.append(f"timeline gap/overlap at shot {index}")
        if end <= start:
            errors.append(f"shot {index} has non-positive duration")
        if not str(shot.get("visual_prompt", "")).strip():
            errors.append(f"shot {index} has no visual prompt")
        if not str(shot.get("continuity_id", "")).strip():
            errors.append(f"shot {index} has no continuity ID")
        cameras.add(shot.get("camera"))
        motions.add(shot.get("camera_motion"))
        cursor = end
    if abs(cursor - duration) > 0.001:
        errors.append("shot timeline does not cover declared story duration")
    if len(shots) >= 4 and len(cameras) < 3:
        errors.append("insufficient camera variety")
    if len(shots) >= 4 and len(motions) < 3:
        errors.append("insufficient camera-motion variety")
    return errors


def validate_frame_sequence(frame_paths: list[Path], expected_size=(540, 960)) -> list[str]:
    errors = []
    if len(frame_paths) < 2:
        return ["at least two rendered frames are required"]
    previous = None
    changed = False
    for path in frame_paths:
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty frame: {path}")
            continue
        try:
            with Image.open(path) as source:
                image = source.convert("RGB")
                if image.size != expected_size:
                    errors.append(f"wrong frame dimensions for {path.name}: {image.size}")
                if previous is not None and ImageChops.difference(previous, image).getbbox():
                    changed = True
                previous = image.copy()
        except Exception as exc:
            errors.append(f"unreadable frame {path}: {exc}")
    if not changed:
        errors.append("all rendered frames are identical or unreadable")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--min-duration", type=float, default=240.0)
    parser.add_argument("--frames", nargs="*", default=[])
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    errors = validate_manifest(manifest, args.min_duration)
    if args.frames:
        errors.extend(validate_frame_sequence([Path(p) for p in args.frames]))
    if errors:
        print("QUALITY GATE FAILED")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print("QUALITY GATE PASSED")


if __name__ == "__main__":
    main()
