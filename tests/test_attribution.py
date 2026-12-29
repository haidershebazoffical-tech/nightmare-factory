from clipping_factory.attribution import add_inspired_by, format_inspired_by


def test_inspired_by_uses_known_creator_handle():
    assert format_inspired_by("Larpniverse", "larpniverse") == "Inspired by Larpniverse (@larpniverse)"


def test_inspired_by_adds_missing_at_sign():
    assert format_inspired_by(handle="creator.name") == "Inspired by @creator.name"


def test_inspired_by_omits_unknown_source():
    assert format_inspired_by() is None
    assert add_inspired_by("Original story") == "Original story"


def test_inspired_by_does_not_duplicate_credit():
    original = "A horror story.\\n\\nInspired by @creator"
    assert add_inspired_by(original, handle="creator") == original


def test_inspired_by_appends_credit_to_description():
    assert add_inspired_by("A horror story.", handle="creator") == "A horror story.\\n\\nInspired by @creator"
