"""Creator attribution helpers for generated post metadata.

Attribution is credit, not a license or permission grant.
"""
from __future__ import annotations

import re


def format_inspired_by(creator: str | None = None, handle: str | None = None) -> str | None:
    """Return a factual 'Inspired by' credit, or None when no source is identified."""
    name = (creator or "").strip()
    tag = (handle or "").strip()
    if tag and not tag.startswith("@"):
        tag = "@" + tag
    if tag:
        tag = re.sub(r"[^@A-Za-z0-9_.]", "", tag)
    if name:
        name = re.sub(r"[\\r\\n]+", " ", name).strip()
    if tag and name and tag.casefold() != ("@" + name.lstrip("@")).casefold():
        return f"Inspired by {name} ({tag})"
    if tag:
        return f"Inspired by {tag}"
    if name:
        return f"Inspired by {name}"
    return None


def add_inspired_by(description: str, creator: str | None = None, handle: str | None = None) -> str:
    """Append one credit to a description without duplicating an existing credit."""
    body = description.rstrip()
    credit = format_inspired_by(creator, handle)
    if not credit:
        return body
    if re.search(r"(?im)^\\s*Inspired by\\s+", body):
        return body
    return f"{body}\\n\\n{credit}" if body else credit
