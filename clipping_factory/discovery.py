"""Metadata-only discovery and ranking for Roblox/horror video references.

This module stores candidate links and public metadata only. It never downloads
or processes third-party media. Rights clearance remains a separate gate.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable
from urllib.parse import urlparse


SUPPORTED_HOSTS = {
    "youtube.com", "www.youtube.com", "youtu.be",
    "tiktok.com", "www.tiktok.com",
    "instagram.com", "www.instagram.com",
}
HORROR_TERMS = {
    "horror", "scary", "roblox", "haunted", "ghost", "monster",
    "creepy", "mystery", "story", "town", "nightmare",
}


@dataclass(frozen=True)
class VideoCandidate:
    url: str
    title: str
    creator: str = ""
    handle: str = ""
    description: str = ""
    views: int = 0
    published_at: str = ""
    source_platform: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def validate_candidate(candidate: VideoCandidate) -> None:
    parsed = urlparse(candidate.url.strip())
    if parsed.scheme != "https" or parsed.netloc.lower() not in SUPPORTED_HOSTS:
        raise ValueError("Candidate must be an HTTPS URL from YouTube, TikTok, or Instagram")
    if not candidate.title.strip():
        raise ValueError("Candidate title is required")
    if candidate.views < 0:
        raise ValueError("views cannot be negative")


def score_candidate(candidate: VideoCandidate) -> int:
    """Rank topical relevance and public reach; not a rights or quality verdict."""
    validate_candidate(candidate)
    text = f"{candidate.title} {candidate.description}".casefold()
    topical = sum(1 for term in HORROR_TERMS if term in text)
    reach = min(20, len(str(max(candidate.views, 0))) * 2)
    return topical * 10 + reach


def rank_candidates(candidates: Iterable[VideoCandidate]) -> list[dict]:
    ranked = []
    for candidate in candidates:
        validate_candidate(candidate)
        ranked.append({
            **candidate.to_dict(),
            "discovery_score": score_candidate(candidate),
            "rights_status": "unverified",
            "media_download_allowed": False,
        })
    return sorted(ranked, key=lambda item: item["discovery_score"], reverse=True)
