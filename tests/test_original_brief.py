from clipping_factory.discovery import VideoCandidate
from clipping_factory.original_brief import build_original_brief


def test_brief_has_four_locales_and_inspiration_credit():
    source = VideoCandidate(
        url="https://www.youtube.com/watch?v=abc",
        title="Roblox haunted town ghost story",
        creator="Example Creator",
        handle="example",
    )
    brief = build_original_brief(source)
    data = brief.to_dict()
    assert set(data["languages"]) == {"it", "en", "de", "hi"}
    assert data["inspiration_credit"] == "Inspired by @example"
    assert data["source_url"] == source.url


def test_brief_does_not_repeat_source_title_or_claim_source_footage_rights():
    source = VideoCandidate(
        url="https://www.youtube.com/watch?v=abc",
        title="In This Town Everyone Must Sleep Before Midnight",
    )
    brief = build_original_brief(source)
    assert source.title not in brief.premise
    assert "do not copy source dialogue" in brief.originality_note


def test_broad_motif_is_classified_without_copying_plot():
    source = VideoCandidate(
        url="https://www.youtube.com/watch?v=abc",
        title="A ghost haunts the old school",
    )
    brief = build_original_brief(source)
    assert brief.motif == "haunted_place"
