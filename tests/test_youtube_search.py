import json
import pytest

from clipping_factory.youtube_search import (
    YouTubeSearchError,
    search_youtube,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


def test_official_youtube_search_returns_metadata_only_and_enriches_views():
    responses = [
        {"items": [{
            "id": {"videoId": "abc123"},
            "snippet": {
                "title": "Roblox Haunted Horror Story",
                "channelTitle": "Creator",
                "description": "A scary Roblox town",
                "publishedAt": "2026-12-01T10:00:00Z",
            },
        }]},
        {"items": [{
            "id": "abc123",
            "statistics": {"viewCount": "12345"},
        }]},
    ]
    requested = []

    def fake_open(url, timeout=20):
        requested.append(url)
        return FakeResponse(responses.pop(0))

    result = search_youtube(
        "Roblox horror story", "en", api_key="test-key", opener=fake_open
    )
    assert len(result) == 1
    assert result[0]["creator"] == "Creator"
    assert result[0]["views"] == 12345
    assert result[0]["rights_status"] == "unverified"
    assert result[0]["media_download_allowed"] is False
    assert "key=test-key" in requested[0]
    assert "regionCode=US" in requested[0]
    assert len(requested) == 2


def test_youtube_search_requires_api_key():
    with pytest.raises(YouTubeSearchError, match="YOUTUBE_API_KEY"):
        search_youtube("Roblox horror", api_key="", opener=lambda *a, **k: None)


def test_youtube_search_validates_language_query_and_limit():
    with pytest.raises(ValueError):
        search_youtube("horror", language="fr", api_key="x")
    with pytest.raises(ValueError):
        search_youtube(" ", api_key="x")
    with pytest.raises(ValueError):
        search_youtube("horror", max_results=51, api_key="x")


def test_youtube_search_handles_empty_results_without_statistics_request():
    calls = []

    def fake_open(url, timeout=20):
        calls.append(url)
        return FakeResponse({"items": []})

    result = search_youtube("Roblox horror", api_key="x", opener=fake_open)
    assert result == []
    assert len(calls) == 1
