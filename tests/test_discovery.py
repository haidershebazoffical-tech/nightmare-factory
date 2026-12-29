import json
import pytest
from clipping_factory.discovery import (
    VideoCandidate, rank_candidates, rank_json_file, search_plan, validate_candidate,
)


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


def test_search_plan_covers_all_four_languages_and_platforms():
    plan = search_plan()
    assert set(plan) == {"it", "en", "de", "hi"}
    assert all({item["platform"] for item in items} == {"youtube", "tiktok", "instagram"}
               for items in plan.values())


def test_rank_json_file_writes_ranked_metadata(tmp_path):
    source = tmp_path / "candidates.json"
    target = tmp_path / "ranked.json"
    source.write_text(json.dumps([
        {"url": "https://youtu.be/abc", "title": "Roblox haunted horror story"}
    ]), encoding="utf-8")
    result = rank_json_file(str(source), str(target))
    saved = json.loads(target.read_text(encoding="utf-8"))
    assert saved == result
    assert saved[0]["rights_status"] == "unverified"


def test_rank_json_file_rejects_non_array(tmp_path):
    source = tmp_path / "bad.json"
    source.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        rank_json_file(str(source), str(tmp_path / "out.json"))
