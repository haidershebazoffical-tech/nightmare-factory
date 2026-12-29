import pytest
from clipping_factory.discovery import VideoCandidate, rank_candidates, validate_candidate


def test_rank_prefers_relevant_horror_roblox_video():
    items = [
        VideoCandidate("https://www.youtube.com/watch?v=abc", "Roblox horror town ghost story", views=120000),
        VideoCandidate("https://www.youtube.com/watch?v=def", "Cooking tutorial", views=5000000),
    ]
    ranked = rank_candidates(items)
    assert ranked[0]["title"] == "Roblox horror town ghost story"


def test_candidate_is_marked_unverified_and_media_not_downloadable():
    item = VideoCandidate("https://youtu.be/abc", "Scary Roblox story")
    result = rank_candidates([item])[0]
    assert result["rights_status"] == "unverified"
    assert result["media_download_allowed"] is False


def test_rejects_non_supported_or_insecure_url():
    with pytest.raises(ValueError):
        validate_candidate(VideoCandidate("http://youtube.com/watch?v=abc", "Horror"))
    with pytest.raises(ValueError):
        validate_candidate(VideoCandidate("https://example.com/video", "Horror"))


def test_rejects_missing_title_and_negative_views():
    with pytest.raises(ValueError):
        validate_candidate(VideoCandidate("https://youtu.be/abc", ""))
    with pytest.raises(ValueError):
        validate_candidate(VideoCandidate("https://youtu.be/abc", "Horror", views=-1))
