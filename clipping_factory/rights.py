"""Fail-closed rights checks for third-party source footage."""
from datetime import date
from typing import Any


class RightsError(ValueError):
    """Raised when source footage is not cleared for the requested use."""


def validate_rights(record: dict[str, Any], platform: str, today: date | None = None) -> None:
    """Require explicit, documented permission before any source is processed.

    This is an operational gate, not a legal determination. A URL alone is not
    proof of permission; the operator must verify the underlying grant.
    """
    today = today or date.today()
    required = ("creator", "source_url", "permission_basis", "proof_url", "expires_on")
    missing = [key for key in required if not str(record.get(key, "")).strip()]
    if missing:
        raise RightsError("Missing rights metadata: " + ", ".join(missing))
    if record.get("permission_status") != "verified":
        raise RightsError("Permission is not marked verified")
    if record.get("commercial_use") is not True:
        raise RightsError("Commercial use is not explicitly permitted")
    allowed = record.get("allowed_platforms")
    if not isinstance(allowed, list) or platform not in allowed:
        raise RightsError(f"Platform not explicitly permitted: {platform}")
    try:
        expiry = date.fromisoformat(str(record["expires_on"]))
    except ValueError as exc:
        raise RightsError("expires_on must use YYYY-MM-DD") from exc
    if expiry < today:
        raise RightsError("Permission has expired")
