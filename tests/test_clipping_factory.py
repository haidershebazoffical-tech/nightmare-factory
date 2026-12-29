from datetime import date
import pytest
from clipping_factory.rights import RightsError, validate_rights
from clipping_factory.clipper import build_ffmpeg_command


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
    with pytest.raises(RightsError, match="not explicitly permitted"):
        validate_rights(approved_record(), "instagram_reels", date(2026, 12, 29)) if False else validate_rights({**approved_record(), "allowed_platforms": ["tiktok"]}, "instagram_reels", date(2026, 12, 29))


def test_expired_permission_is_rejected():
    record = approved_record()
    record["expires_on"] = "2026-01-01"
    with pytest.raises(RightsError, match="expired"):
        validate_rights(record, "tiktok", date(2026, 12, 29))


def test_clip_command_is_vertical_and_duration_limited():
    command = build_ffmpeg_command("input.mp4", "output.mp4", 5, 25)
    assert "1080:1920" in command
    assert "20.000" in command
    with pytest.raises(ValueError):
        build_ffmpeg_command("input.mp4", "output.mp4", 0, 5)
