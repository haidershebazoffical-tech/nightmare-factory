from clipping_factory.discovery import VideoCandidate
from clipping_factory.story_builder import MOTIF_DANGERS, MOTIF_REVEALS, build_story_outline


def candidate():
    return VideoCandidate(
        url="https://www.youtube.com/watch?v=original-seed-01",
        title="Roblox horror story with a ghost",
        creator="Example Creator",
        handle="example",
        description="A haunted town mystery",
    )


def test_outline_has_six_beats_in_all_four_languages():
    outline = build_story_outline(candidate())
    assert set(outline["languages"]) == {"it", "en", "de", "hi"}
    for language in outline["languages"].values():
        assert len(language["beats"]) == 6
        assert all(beat["beat"] and beat["text"] for beat in language["beats"])
        assert language["protagonist"]
        assert language["setting"]
        assert language["clue"]
        assert language["danger"]
        assert language["twist"]


def test_outline_is_reproducible_for_same_seed():
    first = build_story_outline(candidate(), variation_seed="episode-001")
    second = build_story_outline(candidate(), variation_seed="episode-001")
    assert first == second


def test_variation_seed_changes_story_combinations():
    first = build_story_outline(candidate(), variation_seed="episode-001")
    second = build_story_outline(candidate(), variation_seed="episode-002")
    assert any(
        first["languages"][lang]["protagonist"] != second["languages"][lang]["protagonist"]
        or first["languages"][lang]["setting"] != second["languages"][lang]["setting"]
        or first["languages"][lang]["twist"] != second["languages"][lang]["twist"]
        for lang in ("it", "en", "de", "hi")
    )


def test_outline_does_not_reuse_source_title_as_story_text():
    outline = build_story_outline(candidate())
    assert "Roblox horror story with a ghost" not in str(outline["languages"])
    assert "do not copy source" in outline["originality_note"].lower()


def test_detected_motif_changes_the_central_story_rule():
    forbidden = VideoCandidate(
        url="https://www.youtube.com/watch?v=forbidden01",
        title="Nobody may leave after midnight: forbidden rule",
    )
    creature = VideoCandidate(
        url="https://www.youtube.com/watch?v=creature01",
        title="A creature waits under the bridge",
    )
    a = build_story_outline(forbidden)
    b = build_story_outline(creature)
    assert a["motif"] == "forbidden_rule"
    assert b["motif"] == "creature_threat"
    for lang in ("it", "en", "de", "hi"):
        assert a["languages"][lang]["motif_rule"] != b["languages"][lang]["motif_rule"]


def test_inspiration_credit_is_preserved_in_every_locale():
    outline = build_story_outline(candidate())
    assert outline["inspiration_credit"] == "Inspired by @example"
    for language in outline["languages"].values():
        assert language["inspiration_credit"] == "Inspired by @example"


def test_story_danger_is_specific_to_detected_motif():
    creature = VideoCandidate(
        url="https://www.youtube.com/watch?v=creature-coherence",
        title="A creature waits in the dark",
        creator="Creator",
        handle="creator",
    )
    outline = build_story_outline(creature)
    for lang in ("it", "en", "de", "hi"):
        text = outline["languages"][lang]["beats"][2]["text"].casefold()
        assert outline["languages"][lang]["danger"].casefold() in text
        assert outline["languages"][lang]["danger"] == MOTIF_DANGERS["creature_threat"][lang]
        assert outline["languages"][lang]["twist"] == MOTIF_REVEALS["creature_threat"][lang]


def test_empty_or_oversized_variation_seed_is_rejected():
    import pytest
    with pytest.raises(ValueError):
        build_story_outline(candidate(), variation_seed=" ")
    with pytest.raises(ValueError):
        build_story_outline(candidate(), variation_seed="x" * 129)
