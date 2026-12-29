"""Create vertical clips only from footage that passes the rights gate."""
from __future__ import annotations
import argparse
import json
import subprocess
from pathlib import Path
from .rights import validate_rights


def build_ffmpeg_command(source: str, output: str, start: float, end: float) -> list[str]:
    if start < 0 or end <= start:
        raise ValueError("Clip timestamps must satisfy 0 <= start < end")
    duration = end - start
    if duration < 10 or duration > 60:
        raise ValueError("MVP clips must be between 10 and 60 seconds")
    return [
        "ffmpeg", "-y", "-ss", f"{start:.3f}", "-i", source,
        "-t", f"{duration:.3f}", "-vf",
        "crop='if(gte(iw/ih,9/16),ih*9/16,iw)':'if(gte(iw/ih,9/16),ih,iw*16/9)',scale=1080:1920",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", output,
    ]


def _manifest_child(base: Path, value: str, field: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty relative path")
    candidate = Path(value)
    if candidate.is_absolute():
        raise ValueError(f"{field} must stay inside the manifest directory")
    resolved = (base / candidate).resolve()
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"{field} must stay inside the manifest directory") from exc
    return resolved


def create_clip(manifest_path: str, platform: str = "youtube_shorts") -> Path:
    manifest_file = Path(manifest_path).resolve()
    data = json.loads(manifest_file.read_text(encoding="utf-8"))
    validate_rights(data.get("rights", {}), platform)
    base = manifest_file.parent.resolve()
    source = _manifest_child(base, data.get("source_file"), "source_file")
    output = _manifest_child(base, data.get("output_file", "clip-vertical.mp4"), "output_file")
    if source == output:
        raise ValueError("Output file must not overwrite the source video")
    if not source.is_file():
        raise FileNotFoundError(f"Source video not found: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = build_ffmpeg_command(str(source), str(output), float(data["start_seconds"]), float(data["end_seconds"]))
    subprocess.run(command, check=True)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError("FFmpeg completed without producing a non-empty output file")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Rights-aware vertical video clipper")
    parser.add_argument("manifest", help="JSON manifest for an authorized source clip")
    parser.add_argument("--platform", default="youtube_shorts")
    args = parser.parse_args()
    print(create_clip(args.manifest, args.platform))


if __name__ == "__main__":
    main()
