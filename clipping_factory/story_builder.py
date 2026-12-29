"""Deterministic, combinatorial multilingual horror story outlines.

This is a zero-dependency story-structure engine, not an LLM or a full screenplay.
It combines independently authored localized building blocks into six-beat outlines.
"""
from __future__ import annotations

import hashlib
from typing import Any

from .original_brief import build_original_brief
from .discovery import VideoCandidate

LOCALES = ("it", "en", "de", "hi")

# Each locale has parallel authored choices. Selection is seeded, reproducible,
# and independent of the source video's distinctive dialogue or scene sequence.
PARTS: dict[str, dict[str, list[str]]] = {
    "it": {
        "heroes": ["Marta, una studentessa che registra ogni rumore", "Nico, un giovane custode del turno di notte", "Sara, una fotografa che non appare mai negli specchi", "Leo, un ragazzo appena arrivato in città"],
        "places": ["una stazione sotterranea chiusa da anni", "un condominio con un piano che non compare nell'ascensore", "un luna park abbandonato sul bordo della città", "una scuola dove tutte le finestre sono state murate"],
        "clues": ["un messaggio vocale datato domani", "una fotografia in cui compare una persona in più", "un orologio che continua a segnare un'ora impossibile", "una porta che appare soltanto nelle registrazioni"],
        "dangers": ["ogni volta che qualcuno pronuncia il suo nome, una luce si spegne", "le stanze cambiano posto quando nessuno le guarda", "una figura imita i movimenti con alcuni secondi di ritardo", "gli abitanti dimenticano una persona ogni volta che suona una campana"],
        "reveals": ["il segnale non arriva dal luogo: arriva da una versione futura del protagonista", "la figura sta cercando di avvertirli, non di attaccarli", "il posto è costruito intorno a un ricordo che tutti hanno rimosso", "il protagonista ha già vissuto quella notte, ma ogni ciclo perde un dettaglio"],
        "hooks": ["Una luce si accende in un edificio dichiarato vuoto.", "Il telefono vibra, anche se la batteria è stata rimossa.", "Dall'altoparlante arriva una voce che conosce il finale della giornata."],
        "discoveries": ["Seguendo l'indizio, trova una traccia lasciata da qualcuno con la sua stessa calligrafia.", "Le registrazioni mostrano un dettaglio che non era presente quando ha girato il video.", "Una persona del posto riconosce l'indizio e si rifiuta di spiegare perché."],
        "escalations": ["La regola cambia e il percorso di ritorno scompare.", "Un secondo segnale arriva da una stanza che dovrebbe essere vuota.", "Qualcuno ripete esattamente le sue parole prima che le pronunci."],
        "confrontations": ["Il protagonista entra nel punto da cui proviene il segnale e trova una copia incompleta della propria stanza.", "Per fermare l'anomalia deve scegliere quale ricordo sacrificare.", "Affronta la figura senza distogliere lo sguardo e scopre che porta un oggetto del suo passato."],
        "endings": ["All'alba tutto sembra normale, tranne una nuova fotografia appesa al muro.", "Il pericolo scompare, ma il protagonista sente il proprio telefono squillare dall'interno di una parete.", "La città riprende a vivere: soltanto il protagonista ricorda ciò che è successo."]
    },
    "en": {
        "heroes": ["Mara, a student who records every unusual sound", "Noah, a young caretaker on the night shift", "Asha, a photographer who never appears in mirrors", "Eli, a newcomer who knows nobody in town"],
        "places": ["an underground station sealed for decades", "an apartment block with a floor missing from the elevator", "an abandoned amusement park at the edge of town", "a school where every window has been bricked up"],
        "clues": ["a voice message dated tomorrow", "a photograph containing one extra person", "a clock stuck on an impossible time", "a doorway visible only in recordings"],
        "dangers": ["every time someone says the hero's name, another light goes out", "rooms change places whenever nobody is watching", "a figure copies every movement several seconds late", "the townspeople forget one person whenever a bell rings"],
        "reveals": ["the signal is not coming from the location; it is coming from the hero's future self", "the figure is trying to warn them, not attack them", "the place was built around a memory everyone erased", "the hero has lived this night before, losing one detail with every cycle"],
        "hooks": ["A light turns on inside a building officially listed as empty.", "A phone vibrates even though its battery has been removed.", "A speaker announces the ending of a day that has not happened yet."],
        "discoveries": ["Following the clue reveals a message written in the hero's own handwriting.", "The recording contains a detail that was not there when it was filmed.", "A local recognizes the clue and refuses to explain how."],
        "escalations": ["The rule changes and the way back disappears.", "A second signal comes from a room that should be empty.", "Someone repeats the hero's exact words before they are spoken."],
        "confrontations": ["The hero enters the source of the signal and finds an incomplete copy of their own room.", "To stop the anomaly, the hero must choose which memory to sacrifice.", "The hero faces the figure without looking away and notices an object from their own past."],
        "endings": ["By sunrise everything looks normal, except for a new photograph on the wall.", "The danger vanishes, but the hero's phone rings from inside a solid wall.", "The town returns to normal; only the hero remembers what happened."]
    },
    "de": {
        "heroes": ["Mara, eine Schülerin, die jedes ungewöhnliche Geräusch aufnimmt", "Noah, ein junger Hausmeister in der Nachtschicht", "Asha, eine Fotografin, die nie in Spiegeln erscheint", "Eli, ein Neuankömmling, der niemanden in der Stadt kennt"],
        "places": ["ein U-Bahnhof, der seit Jahrzehnten geschlossen ist", "ein Wohnblock mit einem Stockwerk, das im Aufzug fehlt", "ein verlassener Freizeitpark am Stadtrand", "eine Schule, deren Fenster zugemauert wurden"],
        "clues": ["eine Sprachnachricht mit dem Datum von morgen", "ein Foto mit einer zusätzlichen Person", "eine Uhr, die eine unmögliche Zeit anzeigt", "eine Tür, die nur auf Aufnahmen sichtbar ist"],
        "dangers": ["jedes Mal, wenn jemand den Namen der Hauptfigur sagt, erlischt ein weiteres Licht", "Räume wechseln ihren Platz, sobald niemand hinsieht", "eine Gestalt ahmt jede Bewegung mit Sekunden Verzögerung nach", "die Bewohner vergessen bei jedem Glockenschlag eine Person"],
        "reveals": ["das Signal kommt nicht von diesem Ort, sondern vom zukünftigen Ich der Hauptfigur", "die Gestalt will warnen und nicht angreifen", "der Ort wurde um eine Erinnerung gebaut, die alle verdrängt haben", "die Hauptfigur hat diese Nacht schon erlebt und verliert bei jedem Durchlauf ein Detail"],
        "hooks": ["In einem offiziell leerstehenden Gebäude geht ein Licht an.", "Ein Telefon vibriert, obwohl der Akku entfernt wurde.", "Ein Lautsprecher verkündet das Ende eines Tages, der noch nicht stattgefunden hat."],
        "discoveries": ["Die Spur führt zu einer Nachricht in der eigenen Handschrift.", "Auf der Aufnahme erscheint ein Detail, das beim Filmen nicht da war.", "Ein Bewohner erkennt den Hinweis und weigert sich, ihn zu erklären."],
        "escalations": ["Die Regel ändert sich und der Rückweg verschwindet.", "Ein zweites Signal kommt aus einem Raum, der leer sein müsste.", "Jemand wiederholt die Worte der Hauptfigur, bevor sie ausgesprochen werden."],
        "confrontations": ["Am Ursprung des Signals findet die Hauptfigur eine unvollständige Kopie des eigenen Zimmers.", "Um die Anomalie zu stoppen, muss sie eine Erinnerung opfern.", "Sie stellt sich der Gestalt und erkennt einen Gegenstand aus ihrer Vergangenheit."],
        "endings": ["Bei Sonnenaufgang wirkt alles normal, bis auf ein neues Foto an der Wand.", "Die Gefahr verschwindet, doch das Telefon klingelt aus einer massiven Wand.", "Die Stadt kehrt zum Alltag zurück; nur die Hauptfigur erinnert sich."]
    },
    "hi": {
        "heroes": ["मारा, एक छात्रा जो हर अजीब आवाज़ रिकॉर्ड करती है", "नोआ, रात की शिफ्ट में काम करने वाला युवा चौकीदार", "आशा, एक फोटोग्राफर जो आईने में कभी दिखाई नहीं देती", "एली, शहर में नया आया युवक जो किसी को नहीं जानता"],
        "places": ["दशकों से बंद एक भूमिगत स्टेशन", "एक इमारत जिसकी एक मंज़िल लिफ्ट में नहीं दिखती", "शहर के किनारे एक सुनसान मनोरंजन पार्क", "एक स्कूल जिसकी सारी खिड़कियाँ ईंटों से बंद हैं"],
        "clues": ["कल की तारीख वाला एक वॉइस मैसेज", "एक तस्वीर जिसमें एक अनजान व्यक्ति अतिरिक्त है", "एक घड़ी जो असंभव समय पर रुकी है", "एक दरवाज़ा जो केवल रिकॉर्डिंग में दिखता है"],
        "dangers": ["जब भी कोई नायक का नाम लेता है, एक और बत्ती बुझ जाती है", "कोई न देखे तो कमरों की जगह बदल जाती है", "एक आकृति हर हरकत की नकल कुछ सेकंड बाद करती है", "हर घंटी पर शहर के लोग एक व्यक्ति को भूल जाते हैं"],
        "reveals": ["संकेत उस जगह से नहीं, नायक के भविष्य वाले रूप से आ रहा है", "वह आकृति हमला नहीं, चेतावनी देने की कोशिश कर रही है", "यह जगह ऐसी याद के इर्द-गिर्द बनी है जिसे सबने मिटा दिया", "नायक यह रात पहले भी जी चुका है और हर बार एक याद खोता है"],
        "hooks": ["एक ऐसी इमारत में रोशनी जलती है जिसे आधिकारिक रूप से खाली बताया गया है।", "बैटरी निकालने के बाद भी फोन कंपन करता है।", "लाउडस्पीकर ऐसे दिन का अंत बताता है जो अभी आया ही नहीं।"],
        "discoveries": ["सुराग का पीछा करने पर अपने ही हाथ की लिखावट में संदेश मिलता है।", "रिकॉर्डिंग में ऐसा विवरण दिखता है जो फिल्माते समय मौजूद नहीं था।", "एक स्थानीय व्यक्ति सुराग पहचानता है, पर कारण बताने से मना करता है।"],
        "escalations": ["नियम बदल जाता है और वापसी का रास्ता गायब हो जाता है।", "दूसरा संकेत ऐसे कमरे से आता है जो खाली होना चाहिए।", "कोई व्यक्ति नायक के शब्द बोलने से पहले ही दोहरा देता है।"],
        "confrontations": ["संकेत के स्रोत पर पहुँचकर नायक को अपने कमरे की अधूरी नकल मिलती है।", "रहस्य रोकने के लिए नायक को अपनी एक याद छोड़नी पड़ती है।", "नायक उस आकृति के सामने खड़ा रहता है और उसमें अपने अतीत की चीज़ पहचानता है।"],
        "endings": ["सुबह सब सामान्य लगता है, बस दीवार पर एक नई तस्वीर लगी है।", "खतरा चला जाता है, लेकिन फोन एक ठोस दीवार के अंदर से बजता है।", "शहर फिर सामान्य हो जाता है; केवल नायक को सब याद रहता है।"]
    }
}

MOTIF_RULES = {
    "forbidden_rule": {
        "it": "una regola viene annunciata ogni notte e infrangerla cancella una prova dell'esistenza di chi l'ha violata",
        "en": "a new rule is announced each night, and breaking it erases one proof that the rule-breaker ever existed",
        "de": "jede Nacht wird eine neue Regel verkündet; wer sie bricht, verliert einen Beweis seiner Existenz",
        "hi": "हर रात नया नियम घोषित होता है; उसे तोड़ने पर उस व्यक्ति के अस्तित्व का एक सबूत मिट जाता है"
    },
    "identity_mystery": {
        "it": "una seconda versione del protagonista compare nei luoghi prima del suo arrivo",
        "en": "a second version of the hero appears in places before the hero arrives",
        "de": "eine zweite Version der Hauptfigur taucht an Orten auf, bevor sie selbst dort ankommt",
        "hi": "नायक का दूसरा रूप उसके पहुँचने से पहले ही अलग-अलग जगहों पर दिखाई देता है"
    },
    "time_anomaly": {
        "it": "ogni volta che l'orologio torna indietro, una persona perde un ricordo",
        "en": "whenever the clock moves backwards, one person loses a memory",
        "de": "jedes Mal, wenn die Uhr zurückspringt, verliert eine Person eine Erinnerung",
        "hi": "जब भी घड़ी पीछे जाती है, किसी एक व्यक्ति की एक याद मिट जाती है"
    },
    "haunted_place": {
        "it": "il luogo ripete un evento passato, ma ogni notte aggiunge una persona ancora viva",
        "en": "the location repeats an event from the past, adding one living person each night",
        "de": "der Ort wiederholt ein Ereignis aus der Vergangenheit und fügt jede Nacht eine lebende Person hinzu",
        "hi": "वह जगह अतीत की घटना दोहराती है और हर रात उसमें एक जीवित व्यक्ति जुड़ जाता है"
    },
    "creature_threat": {
        "it": "la creatura si avvicina soltanto quando nessuno la osserva direttamente",
        "en": "the creature moves closer only when nobody is looking directly at it",
        "de": "das Wesen kommt nur näher, wenn niemand es direkt ansieht",
        "hi": "वह जीव तभी पास आता है जब कोई उसे सीधे नहीं देख रहा होता"
    },
    "town_secret": {
        "it": "ogni edificio nasconde una stanza che esiste soltanto sulle mappe della città",
        "en": "every building hides a room that exists only on the town's maps",
        "de": "jedes Gebäude verbirgt einen Raum, den es nur auf den Stadtplänen gibt",
        "hi": "हर इमारत में एक ऐसा कमरा छिपा है जो केवल शहर के नक्शों पर मौजूद है"
    },
    "psychological_mystery": {
        "it": "gli oggetti cambiano quando il protagonista smette di ricordare chi li ha posseduti",
        "en": "objects change whenever the hero can no longer remember who owned them",
        "de": "Gegenstände verändern sich, sobald sich die Hauptfigur nicht mehr an ihre Besitzer erinnert",
        "hi": "जब नायक किसी वस्तु के मालिक को भूल जाता है, तो वह वस्तु बदल जाती है"
    }
}

MOTIF_DANGERS = {
    "forbidden_rule": {
        "it": "ogni violazione cancella un ricordo condiviso del protagonista",
        "en": "each violation erases one shared memory of the protagonist",
        "de": "jeder Regelbruch löscht eine gemeinsame Erinnerung an die Hauptfigur",
        "hi": "हर नियम तोड़ने पर नायक की एक साझा याद मिट जाती है"
    },
    "identity_mystery": {
        "it": "la copia arriva sempre qualche minuto prima e lascia indizi sulla prossima scelta",
        "en": "the double always arrives minutes earlier and leaves clues about the hero's next choice",
        "de": "der Doppelgänger erscheint stets Minuten früher und hinterlässt Hinweise auf die nächste Entscheidung",
        "hi": "वह दूसरा रूप हमेशा कुछ मिनट पहले आता है और अगले फैसले का संकेत छोड़ता है"
    },
    "time_anomaly": {
        "it": "a ogni salto indietro, il protagonista perde un ricordo legato a quella fermata temporale",
        "en": "with every backward jump, the hero loses a memory tied to that point in time",
        "de": "bei jedem Sprung zurück verliert die Hauptfigur eine Erinnerung aus diesem Zeitpunkt",
        "hi": "हर बार समय पीछे जाने पर नायक उस पल से जुड़ी एक याद खो देता है"
    },
    "haunted_place": {
        "it": "il luogo ripete la stessa notte e aggiunge ogni volta una nuova persona alla scena",
        "en": "the place repeats the same night and adds one new person to the scene each time",
        "de": "der Ort wiederholt dieselbe Nacht und fügt jedes Mal eine neue Person hinzu",
        "hi": "वह जगह वही रात दोहराती है और हर बार दृश्य में एक नया व्यक्ति जोड़ देती है"
    },
    "creature_threat": {
        "it": "la creatura avanza soltanto quando nessuno la guarda e si blocca appena viene osservata",
        "en": "the creature advances only while nobody watches it and freezes as soon as someone looks",
        "de": "das Wesen bewegt sich nur, wenn niemand hinsieht, und erstarrt sofort bei Blickkontakt",
        "hi": "वह जीव तभी आगे बढ़ता है जब कोई उसे नहीं देखता और देखते ही रुक जाता है"
    },
    "town_secret": {
        "it": "ogni mappa aggiornata rivela una stanza nuova che non esiste negli edifici reali",
        "en": "each updated map reveals a new room that does not exist inside the real buildings",
        "de": "jeder aktualisierte Stadtplan zeigt einen neuen Raum, den es in den echten Gebäuden nicht gibt",
        "hi": "हर नए नक्शे में एक नया कमरा दिखता है जो असली इमारतों में मौजूद नहीं है"
    },
    "psychological_mystery": {
        "it": "gli oggetti cambiano proprietario ogni volta che il protagonista dimentica un volto",
        "en": "objects change owners whenever the hero forgets a face",
        "de": "Gegenstände wechseln ihren Besitzer, sobald die Hauptfigur ein Gesicht vergisst",
        "hi": "जब भी नायक कोई चेहरा भूलता है, वस्तुओं के मालिक बदल जाते हैं"
    }
}


MOTIF_REVEALS = {
    "forbidden_rule": {
        "it": "la quarta regola è stata scritta dal protagonista in un ricordo che non possiede più",
        "en": "the fourth rule was written by the hero in a memory they no longer possess",
        "de": "die vierte Regel wurde von der Hauptfigur in einer Erinnerung geschrieben, die sie nicht mehr besitzt",
        "hi": "चौथा नियम नायक ने ऐसी याद में लिखा था जो अब उसे याद नहीं"
    },
    "identity_mystery": {
        "it": "la copia non vuole sostituire il protagonista: sta cercando di impedirgli di diventare ciò che è diventata lei",
        "en": "the double is not trying to replace the hero; it is trying to stop them from becoming what it became",
        "de": "der Doppelgänger will die Hauptfigur nicht ersetzen, sondern verhindern, dass sie genauso wird",
        "hi": "वह दूसरा रूप नायक की जगह नहीं लेना चाहता; वह उसे अपने जैसा बनने से रोकना चाहता है"
    },
    "time_anomaly": {
        "it": "il messaggio iniziale è stato registrato dal protagonista dopo aver completato il ciclo per la prima volta",
        "en": "the first message was recorded by the hero after completing the loop for the first time",
        "de": "die erste Nachricht wurde von der Hauptfigur aufgenommen, nachdem sie die Zeitschleife erstmals beendet hatte",
        "hi": "पहला संदेश नायक ने समय चक्र पहली बार पूरा करने के बाद रिकॉर्ड किया था"
    },
    "haunted_place": {
        "it": "la stanza riflessa è il ricordo dell'ultima notte del custode, intrappolato nel luogo",
        "en": "the reflected room is the caretaker's memory of their final night, trapped inside the building",
        "de": "der gespiegelte Raum ist die Erinnerung des Hausmeisters an seine letzte Nacht, gefangen im Gebäude",
        "hi": "पानी में दिखने वाला कमरा चौकीदार की आखिरी रात की याद है, जो इमारत में कैद है"
    },
    "creature_threat": {
        "it": "la creatura si ferma perché riconosce nel protagonista la persona che l'ha liberata",
        "en": "the creature stops because it recognizes the hero as the person who set it free",
        "de": "das Wesen hält an, weil es in der Hauptfigur die Person erkennt, die es befreit hat",
        "hi": "वह जीव इसलिए रुकता है क्योंकि वह नायक को अपना मुक्तिदाता पहचानता है"
    },
    "town_secret": {
        "it": "la stanza impossibile è il punto da cui la città cancella i ricordi dei suoi abitanti",
        "en": "the impossible room is where the town erases its residents' memories",
        "de": "im unmöglichen Raum löscht die Stadt die Erinnerungen ihrer Bewohner",
        "hi": "वह असंभव कमरा वही जगह है जहाँ शहर अपने लोगों की यादें मिटाता है"
    },
    "psychological_mystery": {
        "it": "gli oggetti appartenevano a persone che il protagonista ha dimenticato per proteggersi da un ricordo",
        "en": "the objects belonged to people the hero forgot to protect themselves from one memory",
        "de": "die Gegenstände gehörten Menschen, die die Hauptfigur verdrängt hat, um sich vor einer Erinnerung zu schützen",
        "hi": "वे चीज़ें उन लोगों की थीं जिन्हें नायक ने एक याद से बचने के लिए भुला दिया"
    }
}

BEAT_NAMES = {
    "it": ["Apertura", "Indizio", "Escalation", "Confronto", "Rivelazione", "Ultima immagine"],
    "en": ["Cold open", "Clue", "Escalation", "Confrontation", "Reveal", "Final image"],
    "de": ["Einstieg", "Hinweis", "Steigerung", "Konfrontation", "Enthüllung", "Letztes Bild"],
    "hi": ["शुरुआत", "सुराग", "खतरा बढ़ता है", "सामना", "खुलासा", "अंतिम दृश्य"]
}

def _pick(options: list[str], seed_material: bytes, slot: str) -> str:
    """Choose one localized option using an independent, stable slot digest."""
    digest = hashlib.sha256(seed_material + b"|" + slot.encode("utf-8")).digest()
    return options[int.from_bytes(digest[:8], "big") % len(options)]


def build_story_outline(candidate: VideoCandidate, variation_seed: str = "default") -> dict[str, Any]:
    """Build six localized story beats; same inputs reproduce the same outline."""
    if not isinstance(variation_seed, str) or not variation_seed.strip() or len(variation_seed) > 128:
        raise ValueError("variation_seed must be a non-empty string of at most 128 characters")
    brief = build_original_brief(candidate)
    seed_material = (candidate.url + "|" + brief.motif + "|" + variation_seed).encode("utf-8")
    output: dict[str, Any] = {
        "source_url": candidate.url,
        "motif": brief.motif,
        "variation_seed": variation_seed,
        "inspiration_credit": brief.inspiration_credit,
        "originality_note": "Use only broad genre inspiration. Do not copy source footage, dialogue, characters, shot sequence, or distinctive plot.",
        "languages": {},
    }
    for lang in LOCALES:
        p = PARTS[lang]
        hero = _pick(p["heroes"], seed_material, "hero")
        place = _pick(p["places"], seed_material, "place")
        clue = _pick(p["clues"], seed_material, "clue")
        danger = MOTIF_DANGERS[brief.motif][lang]
        reveal = MOTIF_REVEALS[brief.motif][lang]
        motif_rule = MOTIF_RULES[brief.motif][lang]
        hook = _pick(p["hooks"], seed_material, "hook")
        discovery = _pick(p["discoveries"], seed_material, "discovery")
        escalation = _pick(p["escalations"], seed_material, "escalation")
        confrontation = _pick(p["confrontations"], seed_material, "confrontation")
        ending = _pick(p["endings"], seed_material, "ending")
        beats = [
            {"beat": BEAT_NAMES[lang][0], "text": f"{hook} {hero} si trova in {place}." if lang == "it" else
             f"{hook} {hero} is at {place}." if lang == "en" else
             f"{hook} {hero} befindet sich in {place}." if lang == "de" else
             f"{hook} {hero} {place} में है।"},
            {"beat": BEAT_NAMES[lang][1], "text": f"{discovery} L'indizio è: {clue}." if lang == "it" else
             f"{discovery} The clue is: {clue}." if lang == "en" else
             f"{discovery} Der Hinweis lautet: {clue}." if lang == "de" else
             f"{discovery} सुराग है: {clue}।"},
            {"beat": BEAT_NAMES[lang][2], "text": f"{escalation} La regola del fenomeno è: {motif_rule}. {danger}." if lang == "it" else
             f"{escalation} The phenomenon follows this rule: {motif_rule}. {danger}." if lang == "en" else
             f"{escalation} Das Phänomen folgt dieser Regel: {motif_rule}. {danger}." if lang == "de" else
             f"{escalation} इस घटना का नियम है: {motif_rule}। {danger}।"},
            {"beat": BEAT_NAMES[lang][3], "text": confrontation},
            {"beat": BEAT_NAMES[lang][4], "text": reveal},
            {"beat": BEAT_NAMES[lang][5], "text": ending},
        ]
        output["languages"][lang] = {
            "title": brief.languages[lang]["title"],
            "inspiration_credit": brief.inspiration_credit,
            "protagonist": hero,
            "setting": place,
            "clue": clue,
            "danger": danger,
            "motif_rule": motif_rule,
            "twist": reveal,
            "beats": beats,
        }
    return output
