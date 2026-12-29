import pytest
from clipping_factory.discovery import VideoCandidate
from clipping_factory.original_brief import build_original_brief


def candidate(title, description=""):
    return VideoCandidate(url="https://www.youtube.com/watch?v=abc", title=title,
                          description=description, creator="Example Creator", handle="example")


def test_brief_has_four_locales_and_inspiration_credit():
    brief = build_original_brief(candidate("Roblox haunted town ghost story"))
    data = brief.to_dict()
    assert set(data["languages"]) == {"it", "en", "de", "hi"}
    assert data["inspiration_credit"] == "Inspired by @example"
    assert data["source_url"].endswith("v=abc")


def test_brief_does_not_repeat_source_title_or_claim_source_footage_rights():
    source = candidate("In This Town Everyone Must Sleep Before Midnight")
    brief = build_original_brief(source)
    assert source.title not in brief.premise
    assert "never copy source" in brief.originality_note.lower()


@pytest.mark.parametrize("title,expected", [
    ("Nobody may leave after midnight: forbidden rule", "forbidden_rule"),
    ("A stranger is my exact double", "identity_mystery"),
    ("The clock stopped at midnight", "time_anomaly"),
    ("A ghost haunts the old school", "haunted_place"),
    ("A creature waits under the bridge", "creature_threat"),
    ("The secret of the town square", "town_secret"),
    ("A strange unexplained event", "psychological_mystery"),
])
def test_each_broad_motif_selects_its_own_story_family(title, expected):
    assert build_original_brief(candidate(title)).motif == expected


def test_each_motif_has_distinct_titles_and_premises():
    titles, premises = set(), set()
    for title in ("forbidden rule", "identity double", "time clock", "ghost spirit",
                  "monster creature", "town village", "unexplained"):
        brief = build_original_brief(candidate(title))
        titles.add(brief.languages["en"]["title"])
        premises.add(brief.languages["en"]["premise"])
        assert set(brief.languages) == {"it", "en", "de", "hi"}
        assert all(brief.languages[lang]["title"] for lang in ("it", "en", "de", "hi"))
    assert len(titles) == 7
    assert len(premises) == 7


def test_source_title_terms_are_not_used_as_a_plot_template():
    a = build_original_brief(candidate("A ghost in the old school"))
    b = build_original_brief(candidate("A monster in the old school"))
    assert a.premise != b.premise


@pytest.mark.parametrize("title,expected", [
    ("Regola vietata: nessuno deve uscire", "forbidden_rule"),
    ("Ein verbotener Ort: du darfst nicht hinein", "forbidden_rule"),
    ("नियम तोड़ना मना है", "forbidden_rule"),
    ("Il mio sosia vive nella casa accanto", "identity_mystery"),
    ("Mein Doppelgänger steht vor der Tür", "identity_mystery"),
    ("मेरा हमशक्ल रात में आता है", "identity_mystery"),
    ("Viaggio nel tempo e ciclo temporale", "time_anomaly"),
    ("Eine Zeitschleife beginnt um Mitternacht", "time_anomaly"),
    ("समय यात्रा और समय चक्र", "time_anomaly"),
    ("Un luogo infestato da un fantasma", "haunted_place"),
    ("Ein Geist spukt im alten Haus", "haunted_place"),
    ("भूत पुराने स्कूल में रहता है", "haunted_place"),
    ("Una creatura mostruosa nel bosco", "creature_threat"),
    ("Ein Monster verfolgt das Dorf", "creature_threat"),
    ("जंगल में एक राक्षस", "creature_threat"),
    ("Il segreto della città", "town_secret"),
    ("Das Geheimnis der Stadt", "town_secret"),
    ("शहर का रहस्य", "town_secret"),
])
def test_motif_detection_supports_all_four_languages(title, expected):
    assert build_original_brief(candidate(title)).motif == expected
