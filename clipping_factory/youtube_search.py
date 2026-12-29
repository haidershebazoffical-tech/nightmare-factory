"""Official YouTube Data API metadata search adapter.

Searches public metadata only. It never downloads video/audio bytes.
Set YOUTUBE_API_KEY in the environment; keep the key out of source control.
"""
from __future__ import annotations

import argparse
import json
import os
from typing import Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from .discovery import VideoCandidate, rank_candidates

API_BASE = "https://www.googleapis.com/youtube/v3"
LANGUAGE_SETTINGS = {
    "it": {"relevanceLanguage": "it", "regionCode": "IT"},
    "en": {"relevanceLanguage": "en", "regionCode": "US"},
    "de": {"relevanceLanguage": "de", "regionCode": "DE"},
    "hi": {"relevanceLanguage": "hi", "regionCode": "IN"},
}


class YouTubeSearchError(RuntimeError):
    """Raised when the official YouTube metadata API cannot complete a search."""


def _get_json(endpoint: str, params: dict, opener: Callable = urlopen) -> dict:
    url = f"{API_BASE}/{endpoint}?{urlencode(params)}"
    try:
        with opener(url, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        # Do not echo the request URL because it contains the API key.
        detail = "request rejected"
        try:
            body = json.loads(exc.read().decode("utf-8"))
            detail = body.get("error", {}).get("message", detail)
        except (ValueError, AttributeError):
            pass
        raise YouTubeSearchError(f"YouTube API HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise YouTubeSearchError(f"YouTube API network error: {type(exc).__name__}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise YouTubeSearchError("YouTube API returned invalid JSON") from exc
    if not isinstance(payload, dict):
        raise YouTubeSearchError("YouTube API returned an unexpected response")
    return payload


def search_youtube(
    query: str,
    language: str = "en",
    max_results: int = 25,
    api_key: str | None = None,
    opener: Callable = urlopen,
) -> list[dict]:
    """Search YouTube and return ranked candidate metadata, never media files."""
    key = api_key or os.environ.get("YOUTUBE_API_KEY")
    if not key:
        raise YouTubeSearchError("Set YOUTUBE_API_KEY; no key is stored in this repository")
    if language not in LANGUAGE_SETTINGS:
        raise ValueError("language must be one of: it, en, de, hi")
    if not query.strip():
        raise ValueError("query cannot be empty")
    if not 1 <= max_results <= 50:
        raise ValueError("max_results must be between 1 and 50")

    params = {
        "part": "snippet",
        "type": "video",
        "q": query.strip(),
        "maxResults": max_results,
        "order": "relevance",
        "safeSearch": "moderate",
        "key": key,
        **LANGUAGE_SETTINGS[language],
    }
    search_data = _get_json("search", params, opener=opener)
    items = search_data.get("items", [])
    video_ids = []
    candidates = []
    for item in items:
        video_id = item.get("id", {}).get("videoId")
        snippet = item.get("snippet", {})
        if not video_id or not snippet.get("title"):
            continue
        video_ids.append(video_id)
        candidates.append(VideoCandidate(
            url=f"https://www.youtube.com/watch?v={video_id}",
            title=snippet["title"],
            creator=snippet.get("channelTitle", ""),
            description=snippet.get("description", ""),
            published_at=snippet.get("publishedAt", ""),
            source_platform="youtube",
        ))

    views_by_id = {}
    if video_ids:
        stats_data = _get_json("videos", {
            "part": "statistics",
            "id": ",".join(video_ids),
            "key": key,
        }, opener=opener)
        for item in stats_data.get("items", []):
            try:
                views_by_id[item["id"]] = int(item.get("statistics", {}).get("viewCount", 0))
            except (TypeError, ValueError):
                views_by_id[item.get("id", "")] = 0

    enriched = []
    for candidate in candidates:
        video_id = candidate.url.rsplit("=", 1)[-1]
        enriched.append(VideoCandidate(
            **{**candidate.to_dict(), "views": views_by_id.get(video_id, 0)}
        ))
    return rank_candidates(enriched)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search public YouTube horror/Roblox metadata")
    parser.add_argument("--query", required=True)
    parser.add_argument("--lang", choices=LANGUAGE_SETTINGS, default="en")
    parser.add_argument("--max-results", type=int, default=25)
    parser.add_argument("--output", default="youtube-candidates.json")
    args = parser.parse_args()
    results = search_youtube(args.query, args.lang, args.max_results)
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"Saved {len(results)} metadata candidates to {args.output}")


if __name__ == "__main__":
    main()
