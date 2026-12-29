from datetime import date
import json
from pathlib import Path
import pytest
from clipping_factory.rights import RightsError, validate_rights
from clipping_factory.clipper import build_ffmpeg_command, create_clip


def approved_record():
    return {
        "creator": "Creator name", "source_url": "https://example.com/source",
        "permission_basis": "Written creator permission", "proof_url": "https://example.com/permission",
        "expires_on": "2027-12-31", "permission_status": "verified",
        "commercial_use": True, "allowed_platforms": ["youtube_shorts", "tiktok", "instagram_reels"],
    }


def test_verified_permission_allows_requested_platform():
    validate_rights(approved_record(), "tiktok", date(2026, 12, 29))


def test_unverified_permission_is_rejected():
    record = approved_record()
    record["permission_status"] = "pending"
    with pytest.raises(RightsError, match="not marked verified"):
        validate_rights(record, "tiktok", date(2026, 12, 29))


def test_noncommercial_permission_is_rejected():
    record = approved_record()
    record["commercial_use"] = False
    with pytest.raises(RightsError, match="Commercial use"):
        validate_rights(record, "tiktok", date(2026, 12, 29))


def test_unlisted_platform_is_rejected():
    record = approved_record()
    record["allowed_platforms"] = ["tiktok"]
    with pytest.raises(RightsError, match="not explicitly permitted"):
        validate_rights(record, "instagram_reels", date(2026, 12, 29))


def test_expired_permission_is_rejected():
    record = approved_record()
    record["expires_on"] = "2026-01-01"
    with pytest.raises(RightsError, match="expired"):
        validate_rights(record, "tiktok", date(2026, 12, 29))


def test_clip_command_is_vertical_and_duration_limited():
    command = build_ffmpeg_command("input.mp4", "output.mp4", 5, 25)
    assert any("1080:1920" in part for part in command)
    assert "20.000" in command
    with pytest.raises(ValueError):
        build_ffmpeg_command("input.mp4", "output.mp4", 0, 5)


def test_create_clip_invokes_ffmpeg_and_checks_output(tmp_path, monkeypatch):
    source = tmp_path / "source.mp4"
    source.write_bytes(b"fake-source")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "rights": approved_record(), "source_file": "source.mp4",
        "output_file": "render/clip.mp4", "start_seconds": 2, "end_seconds": 18,
    }), encoding="utf-8")
    calls = []
    def fake_run(command, check):
        calls.append((command, check))
        Path(command[-1]).write_bytes(b"fake-mp4")
    monkeypatch.setattr("clipping_factory.clipper.subprocess.run", fake_run)
    result = create_clip(str(manifest), "tiktok")
    assert result.is_file() and result.read_bytes() == b"fake-mp4"
    assert calls[0][1] is True
    assert "1080:1920" in " ".join(calls[0][0])


@pytest.mark.parametrize("source_file,output_file", [
    ("../outside.mp4", "clip.mp4"),
    ("source.mp4", "../outside.mp4"),
    ("/tmp/outside.mp4", "clip.mp4"),
])
def test_manifest_paths_cannot_escape_directory(tmp_path, source_file, output_file):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "rights": approved_record(), "source_file": source_file,
        "output_file": output_file, "start_seconds": 0, "end_seconds": 15,
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="inside the manifest directory"):
        create_clip(str(manifest))


def test_create_clip_refuses_to_overwrite_source(tmp_path):
    source = tmp_path / "source.mp4"
    source.write_bytes(b"source")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "rights": approved_record(), "source_file": "source.mp4",
        "output_file": "source.mp4", "start_seconds": 0, "end_seconds": 15,
    }), encoding="utf-8")
    with pytest.raises(ValueError, match="must not overwrite"):
        create_clip(str(manifest))
