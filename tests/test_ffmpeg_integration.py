"""End-to-end FFmpeg test using a synthetic, locally generated source video.

The source is created by the test itself; no third-party footage or rights are
involved. The manifest's permission record is a test fixture only.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from clipping_factory.clipper import create_clip


@pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and ffprobe are required for the real media integration test",
)
def test_real_ffmpeg_creates_vertical_h264_aac_mp4(tmp_path: Path) -> None:
    source = tmp_path / "synthetic-source.mp4"
    output = tmp_path / "out" / "vertical-clip.mp4"
    manifest = tmp_path / "manifest.json"

    # Generate original test footage and a tone; no external media is downloaded.
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=24",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100",
            "-t", "15", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", str(source),
        ],
        check=True,
    )

    manifest.write_text(
        json.dumps(
            {
                "source_file": source.name,
                "start_seconds": 1,
                "end_seconds": 13,
                "output_file": "out/vertical-clip.mp4",
                "rights": {
                    # Synthetic test fixture only; never use this as a real grant.
                    "creator": "Automated integration test",
                    "source_url": "https://example.com/synthetic-test-source",
                    "permission_basis": "Original synthetic media generated in CI",
                    "proof_url": "https://example.com/test-fixture",
                    "permission_status": "verified",
                    "commercial_use": True,
                    "allowed_platforms": ["youtube_shorts"],
                    "expires_on": "2099-12-31",
                },
            }
        ),
        encoding="utf-8",
    )

    rendered = create_clip(str(manifest), "youtube_shorts")
    assert rendered == output
    assert rendered.is_file() and rendered.stat().st_size > 0

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration:stream=codec_name,width,height",
            "-of", "json", str(rendered),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    metadata = json.loads(probe.stdout)
    video = next(s for s in metadata["streams"] if s.get("codec_name") == "h264")
    audio = next(s for s in metadata["streams"] if s.get("codec_name") == "aac")
    duration = float(metadata["format"]["duration"])

    assert (video["width"], video["height"]) == (1080, 1920)
    assert audio["codec_name"] == "aac"
    assert 11.5 <= duration <= 12.5

