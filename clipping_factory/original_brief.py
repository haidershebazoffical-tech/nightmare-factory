"""Create original multilingual story briefs from broad public metadata themes.

The source title/description is used only to classify broad genre motifs. The
output deliberately avoids copying source wording, plot beats, characters, or
scenes. It is a seed brief, not a finished script or translation service.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from typing import Mapping

from .discovery import VideoCandidate, validate_candidate


@dataclass(frozen=True)
class OriginalBrief:
    source_url: str
    source_creator: str
    source_handle: str
    inspiration_credit: str
    motif: str
    original_title: str
    premise: str
    languages: Mapping[str, dict[str, str]]
    originality_note: str = (
        "New concept seed based on broad genre motifs only; do not copy source "
        "dialogue, characters, scenes, shot sequence, or distinctive plot."
    )

    def to_dict(self) -> dict:
        return asdict(self)


MOTIFS = {
    "forbidden_rule": ("rule", ("forbidden", "must not", "never", "not allowed", "vietato", "verboten", "prohibido")),
    "identity_mystery": ("identity", ("copy", "double", "impostor", "identity", "doppelganger", "clone")),
    "time_anomaly": ("time", ("time", "midnight", "clock", "tomorrow", "yesterday", "tempo", "uhr")),
    "haunted_place": ("haunting", ("haunted", "ghost", "spirit", "haunted house", "fantasma", "geist")),
    "creature_threat": ("creature", ("monster", "creature", "beast", "creepy", "mostro", "monster")),
    "town_secret": ("community", ("town", "village", "city", "townspeople", "paese", "stadt", "dorf")),
}
LOCALIZED = {
    "it": {
        "title": "La porta che compariva solo nelle fotografie",
        "premise": "In una cittadina costruita attorno a una vecchia stazione, una studentessa trova nelle foto di famiglia una porta che non esiste nella realtà. Ogni nuova fotografia mostra la porta più vicina a casa sua. Quando decide di cercarla, scopre che qualcuno dall'altra parte sta fotografando lei.",
        "motif": "mistero soprannaturale",
    },
    "en": {
        "title": "The Door That Appeared Only in Photographs",
        "premise": "In a town built around an abandoned railway station, a student notices a door in old family photographs that does not exist in real life. In every new picture, the door appears closer to her home. When she goes looking for it, someone on the other side is already taking pictures of her.",
        "motif": "supernatural mystery",
    },
    "de": {
        "title": "Die Tür, die nur auf Fotos erschien",
        "premise": "In einer Stadt rund um einen stillgelegten Bahnhof entdeckt eine Schülerin auf alten Familienfotos eine Tür, die es in Wirklichkeit nicht gibt. Auf jedem neuen Bild rückt die Tür näher an ihr Zuhause. Als sie danach sucht, fotografiert bereits jemand auf der anderen Seite sie.",
        "motif": "übernatürliches Geheimnis",
    },
    "hi": {
        "title": "वह दरवाज़ा जो सिर्फ़ तस्वीरों में दिखाई देता था",
        "premise": "एक पुराने रेलवे स्टेशन के आसपास बसे शहर में एक छात्रा को अपनी पुरानी पारिवारिक तस्वीरों में ऐसा दरवाज़ा दिखाई देता है जो असल दुनिया में मौजूद नहीं है। हर नई तस्वीर में वह दरवाज़ा उसके घर के और करीब आ जाता है। जब वह उसे खोजने निकलती है, तो दूसरी तरफ़ कोई पहले से उसकी तस्वीरें ले रहा होता है।",
        "motif": "अलौकिक रहस्य",
    },
}


def _motif(candidate: VideoCandidate) -> str:
    text = f"{candidate.title} {candidate.description}".casefold()
    for motif, (_, terms) in MOTIFS.items():
        if any(term in text for term in terms):
            return motif
    return "psychological_mystery"


def _credit(candidate: VideoCandidate) -> str:
    handle = candidate.handle.strip()
    creator = candidate.creator.strip()
    if handle:
        return f"Inspired by {handle if handle.startswith('@') else '@' + handle}"
    if creator:
        return f"Inspired by {creator}"
    return ""


def build_original_brief(candidate: VideoCandidate) -> OriginalBrief:
    validate_candidate(candidate)
    motif = _motif(candidate)
    # Stable identifier is useful for deduplication without copying source text.
    digest = hashlib.sha256(candidate.url.encode("utf-8")).hexdigest()[:10]
    # The current MVP uses one original concept seed for all locales. Future
    # story expansion can use motif + digest to select different story families.
    localized = {lang: dict(values) for lang, values in LOCALIZED.items()}
    return OriginalBrief(
        source_url=candidate.url,
        source_creator=candidate.creator,
        source_handle=candidate.handle,
        inspiration_credit=_credit(candidate),
        motif=motif,
        original_title=f"{LOCALIZED['en']['title']} [{digest}]",
        premise=(
            "Create an entirely new supernatural mystery in a different setting "
            "with new characters and a different sequence of events. Use the "
            "source only as a broad genre reference. " + LOCALIZED["en"]["premise"]
        ),
        languages=localized,
    )
