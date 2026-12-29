from clipping_factory.discovery import VideoCandidate
from clipping_factory.horror_story_director import build_screenplay, validate_screenplay


def candidate():
    return VideoCandidate(
        url="https://www.youtube.com/watch?v=original-horror-seed",
        title="A creature waits under the bridge",
        creator="Example Creator",
        handle="example",
        description="A strange creature appears after midnight",
    )


def test_builds_complete_four_language_screenplays():
    for language in ("it", "en", "de", "hi"):
        script = build_screenplay(candidate(), language, variation_seed="pilot-001")
        assert script["scene_count"] == 18
        assert script["language"] == language
        assert 240 <= script["estimated_duration_seconds"] <= 300
        assert script["spoken_word_count"] > 0
        assert script["inspiration_credit"] == "Inspired by @example"
        assert validate_screenplay(script) == []


def test_screenplay_is_reproducible_and_seeded():
    a = build_screenplay(candidate(), "en", variation_seed="same")
    b = build_screenplay(candidate(), "en", variation_seed="same")
    c = build_screenplay(candidate(), "en", variation_seed="different")
    assert a == b
    assert a["variation_seed"] != c["variation_seed"]


def test_screenplay_contains_voice_dialogue_and_visual_direction():
    script = build_screenplay(candidate(), "it")
    for scene in script["scenes"]:
        assert scene["narration"]
        assert scene["dialogue"][0]["speaker"]
        assert scene["dialogue"][0]["text"]
        assert scene["dialogue"][0]["word_count"] > 0
        assert scene["camera"]
        assert scene["camera_motion"]
        assert scene["character_action"]
        assert scene["continuity_id"]
        assert scene["environment_lock"]
        assert script["setting"] in scene["visual_prompt"]
        assert "no unrelated locations" in scene["environment_lock"]


def test_invalid_language_and_voice_rate_are_rejected():
    import pytest
    with pytest.raises(ValueError):
        build_screenplay(candidate(), "fr")
    with pytest.raises(ValueError):
        build_screenplay(candidate(), "en", words_per_second=5.0)
    with pytest.raises(ValueError):
        build_screenplay(candidate(), "en", words_per_second=0)
