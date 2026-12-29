"""Multilingual long-form horror screenplay director.

Builds an original, voice-first 4-5 minute screenplay from the metadata-derived
story outline. This is deterministic authored-template generation, not an LLM.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from clipping_factory.discovery import VideoCandidate
from clipping_factory.story_builder import build_story_outline, LOCALES

WPS = {"it": 2.35, "en": 2.40, "de": 2.35, "hi": 2.75}

# Eighteen authored narration passages per locale. Three scenes expand each
# dramatic act; dialogue is separately voiced and never copied from the source.
NARRATION = {
"it": [
"All'inizio sembra una notte normale. Le strade sono vuote, le finestre spente e il protagonista sta tornando a casa, quando un dettaglio fuori posto rompe il silenzio.",
"Il protagonista nota che qualcosa è cambiato nel luogo. Nessuno sembra accorgersene, ma ogni oggetto è disposto come se qualcuno avesse preparato una scena apposta per lui.",
"Prima di andarsene, controlla il telefono. C'è una registrazione nuova, creata pochi secondi prima, e la voce sembra conoscere una cosa che non ha ancora raccontato a nessuno.",
"Seguendo il primo indizio, entra più a fondo nell'edificio. Il rumore dei passi rimbalza sulle pareti, ma una seconda serie di passi continua anche quando lui si ferma.",
"Una persona del posto lo riconosce e cambia immediatamente espressione. Non vuole spiegare ciò che sa; gli consegna soltanto un oggetto e gli chiede di non usarlo.",
"L'oggetto mostra un dettaglio impossibile. La data è futura, ma la calligrafia è identica a quella del protagonista. Sul retro compare una frase che descrive esattamente il prossimo evento.",
"A questo punto la regola del fenomeno diventa chiara. Non è un caso isolato: ogni volta che il protagonista prova a ignorarla, la situazione peggiora e lascia una prova concreta.",
"Per verificare la regola, prepara un piccolo esperimento. Segna il pavimento, lascia una luce accesa e registra la stanza da due angolazioni diverse, senza interrompere la ripresa.",
"Il test sembra funzionare, finché le due registrazioni mostrano risultati incompatibili. In una versione il corridoio è vuoto; nell'altra, una figura è già dietro di lui.",
"Il protagonista corre verso l'uscita, ma il percorso non coincide più con quello che ricorda. Le porte conducono alla stessa stanza e il segnale del telefono scompare.",
"Quando finalmente trova un riparo, ascolta tutta la registrazione. Sotto la propria voce c'è un'altra voce, più bassa, che pronuncia il suo nome e anticipa la sua prossima scelta.",
"Le tracce conducono al punto più vecchio dell'edificio. Qui l'aria è immobile, gli orologi sono fermi e ogni oggetto sembra appartenere a una versione precedente della stessa notte.",
"Il protagonista incontra la presenza che ha seguito i suoi movimenti. Non attacca subito: resta immobile, osserva e ripete un gesto che il protagonista ricorda soltanto dall'infanzia.",
"Il dettaglio rivela che il fenomeno non è arrivato per caso. Il protagonista è collegato alla sua origine, e la prova che cercava era stata lasciata da lui stesso.",
"Adesso deve scegliere: distruggere l'unico indizio e perdere la possibilità di capire, oppure usarlo e rischiare di completare il meccanismo che lo tiene intrappolato.",
"Con le mani tremanti, compie la scelta. Le luci si spengono una dopo l'altra, il rumore cessa e per qualche secondo non rimane altro che il respiro del protagonista.",
"Quando torna la luce, il luogo sembra normale. Il protagonista esce e trova la strada vuota, ma un particolare dimostra che la notte non è finita davvero.",
"L'ultima registrazione si avvia da sola. La voce del protagonista sussurra una frase nuova, mentre sullo sfondo compare un'ombra che prima non c'era."
],
"en": [
"At first, it looks like an ordinary night. The streets are empty, the windows are dark, and the protagonist is heading home when one detail breaks the silence.",
"The protagonist notices that something in the location has changed. Nobody else seems to see it, but every object looks arranged as if someone prepared the scene for this exact visitor.",
"Before leaving, the protagonist checks the phone. A new recording has appeared, created only seconds ago, and the voice knows something that has never been shared.",
"Following the first clue, the protagonist moves deeper into the building. Footsteps echo along the walls, but a second set keeps moving even after the protagonist stops.",
"A local recognizes the protagonist and immediately changes expression. They refuse to explain what they know, hand over one small object, and warn against using it.",
"The object contains an impossible detail. Its date is in the future, but the handwriting belongs to the protagonist. On the back, a sentence describes the next event exactly.",
"Now the phenomenon's rule becomes clear. This is not an isolated accident: whenever the protagonist tries to ignore the rule, the danger grows and leaves physical evidence behind.",
"To test the rule, the protagonist prepares a simple experiment. The floor is marked, one light stays on, and two cameras record the room from different angles.",
"The test appears to work until both recordings show incompatible results. In one version the hallway is empty; in the other, a figure is already standing behind the protagonist.",
"The protagonist runs for the exit, but the route no longer matches memory. Every door leads to the same room, and the phone signal disappears without warning.",
"After finding temporary shelter, the protagonist listens to the entire recording. Beneath the familiar voice, another voice says the protagonist's name and predicts the next decision.",
"The clues lead to the oldest part of the building. The air is still, every clock has stopped, and each object seems to belong to an earlier version of this night.",
"The protagonist finally faces the presence that has followed every movement. It does not attack; it watches, then repeats a gesture remembered only from childhood.",
"That detail reveals the phenomenon did not arrive by accident. The protagonist is connected to its origin, and the evidence being searched for was left by the protagonist.",
"One choice remains: destroy the only clue and lose the chance to understand, or use it and risk completing the mechanism that has kept the protagonist trapped.",
"With shaking hands, the protagonist makes the choice. Lights go out one by one, the noise stops, and for several seconds only breathing can be heard.",
"When the lights return, the location looks normal. The protagonist steps outside and finds an empty street, but one detail proves the night is not truly over.",
"The final recording starts by itself. The protagonist's voice whispers a new sentence, while a shadow appears in the background where nothing stood before."
],
"de": [
"Zunächst wirkt es wie eine gewöhnliche Nacht. Die Straßen sind leer, die Fenster dunkel, und die Hauptfigur geht nach Hause, als ein einziges Detail die Stille durchbricht.",
"Die Hauptfigur bemerkt, dass sich etwas am Ort verändert hat. Niemand sonst scheint es zu sehen, doch jeder Gegenstand wirkt absichtlich für diesen Besucher angeordnet.",
"Vor dem Gehen prüft die Hauptfigur das Telefon. Eine neue Aufnahme ist erschienen, nur Sekunden alt, und die Stimme kennt etwas, das noch niemand erfahren hat.",
"Auf der Suche nach dem ersten Hinweis geht die Hauptfigur tiefer in das Gebäude. Schritte hallen durch den Flur, doch weitere Schritte gehen weiter, obwohl sie stehen bleibt.",
"Eine Person aus der Gegend erkennt die Hauptfigur und verändert sofort den Gesichtsausdruck. Sie erklärt nichts, übergibt nur einen Gegenstand und warnt davor, ihn zu benutzen.",
"Der Gegenstand zeigt ein unmögliches Detail. Das Datum liegt in der Zukunft, aber die Handschrift gehört der Hauptfigur. Auf der Rückseite steht das nächste Ereignis genau beschrieben.",
"Nun wird die Regel des Phänomens deutlich. Es ist kein Einzelfall: Jedes Mal, wenn die Hauptfigur die Regel ignoriert, wächst die Gefahr und hinterlässt sichtbare Spuren.",
"Um die Regel zu prüfen, bereitet die Hauptfigur einen einfachen Versuch vor. Sie markiert den Boden, lässt ein Licht an und filmt den Raum aus zwei Richtungen.",
"Der Versuch scheint zu funktionieren, bis beide Aufnahmen widersprüchliche Ergebnisse zeigen. In einer Version ist der Flur leer; in der anderen steht eine Gestalt dahinter.",
"Die Hauptfigur rennt zum Ausgang, doch der Weg stimmt nicht mehr mit der Erinnerung überein. Jede Tür führt in denselben Raum, und das Telefonsignal verschwindet.",
"Nach einem kurzen Versteck hört die Hauptfigur die gesamte Aufnahme ab. Unter der vertrauten Stimme spricht eine zweite Stimme den Namen und sagt die nächste Entscheidung voraus.",
"Die Spuren führen zum ältesten Teil des Gebäudes. Die Luft steht still, alle Uhren sind angehalten, und jeder Gegenstand scheint aus einer früheren Version dieser Nacht zu stammen.",
"Endlich steht die Hauptfigur der Präsenz gegenüber, die jede Bewegung verfolgt hat. Sie greift nicht an, sondern beobachtet und wiederholt eine längst vergessene Kindheitsgeste.",
"Dieses Detail zeigt, dass das Phänomen nicht zufällig entstanden ist. Die Hauptfigur ist mit seinem Ursprung verbunden, und der gesuchte Beweis wurde von ihr selbst hinterlassen.",
"Eine Entscheidung bleibt: den einzigen Hinweis zerstören und auf jede Erklärung verzichten oder ihn benutzen und den Mechanismus vollenden, der die Hauptfigur gefangen hält.",
"Mit zitternden Händen trifft sie die Entscheidung. Die Lichter erlöschen nacheinander, das Geräusch verstummt, und einige Sekunden lang ist nur noch Atmen zu hören.",
"Als das Licht zurückkehrt, wirkt der Ort normal. Die Hauptfigur tritt hinaus auf eine leere Straße, doch ein Detail beweist, dass die Nacht nicht vorbei ist.",
"Die letzte Aufnahme startet von selbst. Die Stimme der Hauptfigur flüstert einen neuen Satz, während im Hintergrund ein Schatten erscheint, wo zuvor keiner war."
],
"hi": [
"शुरुआत में यह एक सामान्य रात लगती है। सड़कें खाली हैं, खिड़कियाँ अँधेरी हैं और नायक घर लौट रहा है, तभी एक छोटी बात सन्नाटे को तोड़ देती है।",
"नायक देखता है कि उस जगह पर कुछ बदल गया है। किसी और को यह दिखाई नहीं देता, लेकिन हर चीज़ ऐसे रखी है जैसे यह दृश्य उसी के लिए बनाया गया हो।",
"जाने से पहले नायक फोन देखता है। उसमें कुछ सेकंड पहले बनी एक नई रिकॉर्डिंग है, और आवाज़ ऐसी बात जानती है जो नायक ने किसी को नहीं बताई।",
"पहले सुराग का पीछा करते हुए नायक इमारत के अंदर जाता है। कदमों की आवाज़ दीवारों से लौटती है, लेकिन नायक रुकने के बाद भी दूसरे कदम चलते रहते हैं।",
"वहाँ का एक व्यक्ति नायक को पहचानकर तुरंत घबरा जाता है। वह कुछ समझाने से मना करता है, बस एक छोटी चीज़ देता है और उसे इस्तेमाल न करने की चेतावनी देता है।",
"उस चीज़ पर एक असंभव बात लिखी है। तारीख आने वाले कल की है, लेकिन लिखावट नायक की अपनी है। पीछे लिखा वाक्य अगली घटना का बिल्कुल सही वर्णन करता है।",
"अब इस घटना का नियम साफ होने लगता है। यह कोई अकेली दुर्घटना नहीं है; जब भी नायक नियम को अनदेखा करता है, खतरा बढ़ता है और कोई ठोस निशान छोड़ता है।",
"नियम जाँचने के लिए नायक एक छोटा प्रयोग करता है। फर्श पर निशान लगाता है, एक बत्ती जलती छोड़ता है और कमरे को दो अलग दिशाओं से रिकॉर्ड करता है।",
"प्रयोग सफल लगता है, लेकिन दोनों रिकॉर्डिंग में अलग दृश्य दिखाई देते हैं। एक में गलियारा खाली है; दूसरी में नायक के पीछे एक आकृति खड़ी है।",
"नायक बाहर की ओर दौड़ता है, पर रास्ता उसकी याद से मेल नहीं खाता। हर दरवाज़ा उसी कमरे में खुलता है और फोन का सिग्नल अचानक गायब हो जाता है।",
"कुछ देर छिपने के बाद नायक पूरी रिकॉर्डिंग सुनता है। अपनी आवाज़ के नीचे दूसरी आवाज़ उसका नाम लेती है और उसके अगले फैसले की भविष्यवाणी करती है।",
"सुराग इमारत के सबसे पुराने हिस्से तक पहुँचते हैं। हवा बिल्कुल स्थिर है, सारी घड़ियाँ रुकी हैं और हर वस्तु इस रात के किसी पुराने रूप से जुड़ी लगती है।",
"आखिरकार नायक उस मौजूदगी के सामने खड़ा होता है जो हर हरकत का पीछा कर रही थी। वह हमला नहीं करती, बस बचपन का एक भूला हुआ इशारा दोहराती है।",
"यह बात बताती है कि यह घटना अचानक शुरू नहीं हुई। नायक इसका कारण बनने वाली घटना से जुड़ा है, और जिस सबूत को वह खोज रहा था, उसे उसी ने छोड़ा था।",
"अब केवल एक फैसला बचा है: आखिरी सुराग नष्ट करके सच जानने का मौका खो देना, या उसे इस्तेमाल करके उस जाल को पूरा करने का जोखिम उठाना।",
"काँपते हाथों से नायक फैसला करता है। बत्तियाँ एक-एक करके बुझती हैं, आवाज़ रुक जाती है और कुछ पल तक केवल साँसों की आवाज़ सुनाई देती है।",
"रोशनी लौटती है तो जगह सामान्य दिखती है। नायक बाहर खाली सड़क पर आता है, लेकिन एक छोटी बात साबित करती है कि यह रात अभी खत्म नहीं हुई।",
"आखिरी रिकॉर्डिंग अपने आप चलने लगती है। नायक की आवाज़ एक नया वाक्य फुसफुसाती है और पीछे वहाँ एक परछाईं दिखाई देती है जहाँ पहले कुछ नहीं था।"
]
}

DIALOGUE = {
"it": ["«Non doveva esserci nessuno qui.»","«Questa cosa non era qui prima.»","«Io non ho registrato questo messaggio.»","«Fermati. C'è qualcuno dietro di noi.»","«Prendi questo, ma non accenderlo.»","«Questa è la mia calligrafia.»","«Quindi la regola era vera.»","«Se resta acceso, possiamo vedere tutto.»","«In quella ripresa c'è qualcuno!»","«La porta era dall'altra parte.»","«Quella voce conosce il mio nome.»","«Siamo già stati qui.»","«Perché conosce quel gesto?»","«Sono stato io a iniziare tutto?»","«Se lo uso, potrei non tornare.»","«Non sento più niente.»","«È finita… vero?»","«No. C'è ancora qualcuno.»"],
"en": ["“Nobody was supposed to be here.”","“That was not here before.”","“I never recorded this message.”","“Stop. Someone is behind us.”","“Take this, but do not switch it on.”","“That is my handwriting.”","“So the rule was real.”","“If it stays on, we can see everything.”","“There is someone in that recording!”","“The door was on the other side.”","“That voice knows my name.”","“We have been here before.”","“Why does it know that gesture?”","“Was I the one who started this?”","“If I use it, I may never return.”","“I cannot hear anything now.”","“It is over… right?”","“No. Someone is still here.”"],
"de": ["„Hier sollte niemand sein.“","„Das war vorher nicht hier.“","„Diese Nachricht habe ich nicht aufgenommen.“","„Warte. Hinter uns ist jemand.“","„Nimm das, aber schalte es nicht ein.“","„Das ist meine Handschrift.“","„Die Regel war also echt.“","„Wenn es anbleibt, sehen wir alles.“","„Auf dieser Aufnahme ist jemand!“","„Die Tür war auf der anderen Seite.“","„Diese Stimme kennt meinen Namen.“","„Wir waren schon einmal hier.“","„Warum kennt es diese Geste?“","„Habe ich das alles begonnen?“","„Wenn ich es benutze, komme ich vielleicht nie zurück.“","„Ich höre jetzt gar nichts mehr.“","„Es ist vorbei… oder?“","„Nein. Hier ist noch jemand.“"],
"hi": ["“यहाँ कोई नहीं होना चाहिए था।”","“यह चीज़ पहले यहाँ नहीं थी।”","“मैंने यह संदेश रिकॉर्ड नहीं किया।”","“रुको। हमारे पीछे कोई है।”","“इसे ले लो, लेकिन चालू मत करना।”","“यह मेरी ही लिखावट है।”","“तो यह नियम सच था।”","“अगर यह जलता रहे, तो सब दिखेगा।”","“उस रिकॉर्डिंग में कोई है!”","“दरवाज़ा दूसरी तरफ था।”","“वह आवाज़ मेरा नाम जानती है।”","“हम यहाँ पहले भी आ चुके हैं।”","“इसे वह इशारा कैसे पता है?”","“क्या यह सब मैंने शुरू किया था?”","“इसे इस्तेमाल किया तो शायद लौट न पाऊँ।”","“अब मुझे कुछ सुनाई नहीं दे रहा।”","“सब खत्म हो गया… है ना?”","“नहीं। यहाँ कोई और भी है।”"]
}

VISUALS = [
("establishing_wide","slow_dolly_in","Establish the same location at night; show its entrance and central space, with one practical light turning on."),
("character_medium","lateral_track","Blocky protagonist walks, notices a misplaced object and stops; readable body acting."),
("prop_insert","rack_focus","A phone or recording device reveals a new clue linked to this location; the protagonist reacts."),
("over_shoulder","creeping_push","Follow protagonist into a long corridor; a second shadow moves after the protagonist stops."),
("two_plane_medium","slow_pan","Local witness passes a small object across frame; keep both characters separated in depth."),
("detail_insert","macro_push","Close-up of the clue and its impossible detail; keep all evidence physically grounded, with no floating text."),
("low_medium","slow_dolly_in","A light extinguishes behind the protagonist as the supernatural rule takes effect."),
("top_down","subtle_orbit","Protagonist marks the floor and positions two cameras; props remain grounded."),
("split_depth_wide","rack_focus","Two monitors show incompatible corridor states; a silhouette is visible in only one."),
("handheld_follow","tracking_run","Protagonist runs through repeating doors; maintain screen direction and foot contact."),
("reaction_close","slow_push","Protagonist listens; a second voice is implied by a speaker vibration and a frightened reaction."),
("wide_reveal","slow_pan","Oldest section of the same location, stopped clocks, dust, and repeating environmental details."),
("low_angle_two_plane","creeping_push","Threat silhouette repeats a childhood gesture; do not reveal its full face yet."),
("over_shoulder_reveal","pull_back","A clue connects the protagonist to the origin; show the same personal object in both spaces."),
("medium_choice","slow_orbit","Protagonist holds the clue between two possible actions; pause before the decision."),
("wide_dark_transition","slow_pull_back","Lights extinguish sequentially; keep protagonist silhouette readable."),
("exterior_wide","slow_dolly_out","At dawn, show the entrance of the same location; it looks normal except for one impossible detail."),
("final_static_reveal","slow_push","Phone recording plays by itself; a new shadow enters the far background.")
]

BEATS = ["opening","opening","opening","clue","clue","clue","escalation","escalation","escalation","confrontation","confrontation","confrontation","reveal","reveal","reveal","ending","ending","ending"]


def _word_count(text: str) -> int:
    return len(text.split())


def _fill(template: str, values: dict[str, str]) -> str:
    return template.format(**values)


def build_screenplay(candidate: VideoCandidate, language: str,
                     variation_seed: str = "episode-001",
                     words_per_second: float | None = None) -> dict[str, Any]:
    """Create an 18-scene original screenplay with estimated voice-first timing."""
    if language not in LOCALES:
        raise ValueError("language must be it, en, de or hi")
    if not isinstance(variation_seed, str) or not variation_seed.strip() or len(variation_seed) > 128:
        raise ValueError("variation_seed must be a non-empty string of at most 128 characters")
    rate = float(WPS[language] if words_per_second is None else words_per_second)
    if not 1.5 <= rate <= 4.0:
        raise ValueError("words_per_second must be between 1.5 and 4.0")

    outline = build_story_outline(candidate, variation_seed)
    story = outline["languages"][language]
    hero_name = story["protagonist"].split(",")[0].split("，")[0]
    values = {
        "hero": story["protagonist"], "name": hero_name, "place": story["setting"],
        "clue": story["clue"], "danger": story["danger"],
        "rule": story["motif_rule"], "twist": story["twist"], "ending": story["beats"][-1]["text"]
    }
    scenes = []
    cursor = 0.0
    for index, (narration_template, dialogue, visual) in enumerate(
        zip(NARRATION[language], DIALOGUE[language], VISUALS), start=1
    ):
        beat_scene_map = {1: 0, 4: 1, 7: 2, 10: 3, 14: 4, 17: 5}
        clue_templates = {
            "it": "Il vero indizio è {clue}. Il suo dettaglio impossibile appare quando il protagonista distoglie lo sguardo; ogni registrazione mostra una versione diversa.",
            "en": "The central clue is {clue}. Its impossible detail appears when the protagonist looks away; every recording shows a different version.",
            "de": "Der zentrale Hinweis ist {clue}. Sein unmögliches Detail erscheint, wenn die Hauptfigur wegschaut; jede Aufnahme zeigt eine andere Version.",
            "hi": "मुख्य सुराग {clue} है। उसका असंभव विवरण तभी दिखता है जब नायक नज़र हटाता है; हर रिकॉर्डिंग में अलग रूप दिखाई देता है।",
        }
        bridge_templates = {
            "it": {
                2: "La luce dietro di lei si spegne, ma quella davanti si accende.",
                6: "La regola è {rule}; ora sa cosa non deve fare.",
                8: "Per un istante, il risultato coincide con ciò che aveva previsto.",
                11: "La voce continua anche dopo che il dispositivo viene spento.",
                15: "Ogni secondo rende la decisione più pericolosa.",
                18: "La registrazione conserva un rumore mai sentito dal vivo.",
            },
            "en": {
                2: "The light behind her dies; the one ahead turns on.",
                6: "The rule is {rule}; now she knows what to avoid.",
                8: "For one moment, the result matches her prediction.",
                11: "The voice continues after the device has been switched off.",
                15: "Every passing second makes the decision more dangerous.",
                18: "The recording holds a sound nobody heard in person.",
            },
            "de": {
                2: "Das Licht hinter ihr erlischt; das vor ihr geht an.",
                6: "Die Regel lautet {rule}; jetzt weiß sie, was sie meiden muss.",
                8: "Für einen Moment entspricht das Ergebnis ihrer Vorhersage.",
                11: "Die Stimme spricht weiter, obwohl das Gerät ausgeschaltet ist.",
                15: "Mit jeder Sekunde wird die Entscheidung gefährlicher.",
                18: "Die Aufnahme enthält ein Geräusch, das niemand live hörte.",
            },
            "hi": {
                2: "उसके पीछे की बत्ती बुझती है, आगे की अपने आप जलती है।",
                6: "नियम है {rule}; अब उसे पता है कि क्या नहीं करना।",
                8: "एक पल के लिए नतीजा उसकी उम्मीद जैसा निकलता है।",
                11: "यंत्र बंद होने के बाद भी आवाज़ चलती रहती है।",
                15: "हर बीतता पल फैसले को और खतरनाक बनाता है।",
                18: "रिकॉर्डिंग में ऐसी आवाज़ है जिसे किसी ने सच में नहीं सुना।",
            },
        }
        if index in beat_scene_map:
            narration = story["beats"][beat_scene_map[index]]["text"]
        elif index == 6:
            narration = _fill(clue_templates[language], values)
        else:
            narration = _fill(narration_template, values)
        if index in bridge_templates[language]:
            narration += " " + _fill(bridge_templates[language][index], values)
        count = _word_count(narration) + _word_count(dialogue)
        duration = count / rate
        start, end = round(cursor, 3), round(cursor + duration, 3)
        shot_type, camera_motion, visual_action = visual
        speaker = hero_name
        if index == 5:
            speaker = {"it": "Testimone", "en": "Local witness", "de": "Zeuge", "hi": "गवाह"}[language]
        elif index in (11, 18):
            speaker = {"it": "Voce registrata", "en": "Recorded voice", "de": "Aufgezeichnete Stimme", "hi": "रिकॉर्ड की गई आवाज़"}[language]
        scenes.append({
            "scene_id": f"{language}-scene-{index:02d}",
            "scene_number": index,
            "act": BEATS[index-1],
            "start": start, "end": end,
            "estimated_duration_seconds": round(duration, 3),
            "timing_source": "estimated_from_script_words",
            "narration": narration,
            "dialogue": [{"speaker": speaker, "text": dialogue, "word_count": _word_count(dialogue)}],
            "spoken_word_count": count,
            "visual_prompt": f"Polished Roblox-like blocky 3D horror machinima. {visual_action} Location continuity: {story['setting']}. Protagonist: {story['protagonist']}.",
            "camera": shot_type,
            "camera_motion": camera_motion,
            "character_action": visual_action,
            "emotion": ["curious","uneasy","worried","afraid","panicked","shocked"][min((index-1)//3,5)],
            "environment_action": "Preserve set layout, prop placement, character proportions, and screen direction.",
            "lighting": ["cold moonlight","flickering practical lights","narrow flashlight beam","deep blue shadows"][(index-1)%4],
            "sound_cues": ["night ambience","single impact","phone vibration","low tension drone"][(index-1)%4],
            "continuity_id": f"{language}-location-main",
            "character_lock": f"Keep the same blocky avatar for {hero_name}: identical face, hair, outfit, body proportions and colors in every scene."
        })
        cursor = end

    total_words = sum(s["spoken_word_count"] for s in scenes)
    duration = round(cursor, 3)
    if not 240 <= duration <= 300:
        raise ValueError(
            f"screenplay duration estimate is {duration}s, outside 240-300s; "
            f"adjust narration density or voice rate (word_count={total_words}, wps={rate})"
        )
    return {
        "title": story["title"],
        "source_url": candidate.url,
        "variation_seed": variation_seed,
        "inspiration_credit": story["inspiration_credit"],
        "language": language,
        "format": "youtube_longform_16_9",
        "target_duration_seconds": 270,
        "estimated_duration_seconds": duration,
        "spoken_word_count": total_words,
        "words_per_second": rate,
        "timing_mode": "estimated_until_real_voice_recording",
        "scene_count": len(scenes),
        "motif": outline["motif"],
        "setting": story["setting"],
        "story_anchors": {
            "clue": story["clue"],
            "motif_rule": story["motif_rule"],
            "danger": story["danger"],
            "twist": story["twist"],
            "beats": [beat["text"] for beat in story["beats"]],
        },
        "originality_note": outline["originality_note"],
        "scenes": scenes,
        "production_note": "Screenplay and visual direction only. TTS, measured word timestamps, rendering and final MP4 are separate pipeline stages."
    }


def validate_screenplay(screenplay: dict[str, Any]) -> list[str]:
    errors = []
    scenes = screenplay.get("scenes", [])
    if len(scenes) != screenplay.get("scene_count") or len(scenes) != 18:
        errors.append("screenplay must contain exactly 18 scenes")
    if screenplay.get("language") not in LOCALES:
        errors.append("unsupported language")
    cursor = 0.0
    ids = set()
    for scene in scenes:
        if scene["scene_id"] in ids:
            errors.append("duplicate scene id")
        ids.add(scene["scene_id"])
        if abs(float(scene["start"]) - cursor) > 0.01:
            errors.append(f"timeline gap before {scene['scene_id']}")
        if float(scene["end"]) <= float(scene["start"]):
            errors.append(f"invalid duration in {scene['scene_id']}")
        if not scene.get("narration") or not scene.get("dialogue"):
            errors.append(f"missing spoken content in {scene['scene_id']}")
        if not scene.get("visual_prompt") or not scene.get("character_action"):
            errors.append(f"missing visual direction in {scene['scene_id']}")
        cursor = float(scene["end"])
    if abs(cursor - float(screenplay.get("estimated_duration_seconds", 0))) > 0.01:
        errors.append("duration does not match scene timeline")
    if not 240 <= cursor <= 300:
        errors.append("estimated duration is outside 4-5 minute target")
    if screenplay.get("timing_mode") != "estimated_until_real_voice_recording":
        errors.append("timing mode must disclose estimates until voice is measured")
    setting = screenplay.get("setting", "")
    anchors = screenplay.get("story_anchors", {})
    if not setting:
        errors.append("screenplay is missing its canonical setting")
    for scene in scenes:
        if setting and setting not in scene.get("visual_prompt", ""):
            errors.append(f"location continuity mismatch in {scene['scene_id']}")
    if len(anchors.get("beats", [])) != 6:
        errors.append("screenplay must retain all six story beats")
    else:
        for scene_number, beat_index in {1: 0, 4: 1, 7: 2, 10: 3, 14: 4, 17: 5}.items():
            if scenes[scene_number - 1].get("narration") != anchors["beats"][beat_index]:
                errors.append(f"story beat {beat_index + 1} is missing from scene {scene_number}")
    if anchors.get("clue") and anchors["clue"] not in scenes[5].get("narration", ""):
        errors.append("central clue is missing from scene 6")
    if any("Empty night street" in s.get("visual_prompt", "") for s in scenes):
        errors.append("generic street visual conflicts with canonical setting")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, help="JSON file containing source metadata only")
    parser.add_argument("--language", choices=LOCALES, required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", default="episode-001")
    args = parser.parse_args()
    raw = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    candidate = VideoCandidate(**raw)
    screenplay = build_screenplay(candidate, args.language, variation_seed=args.seed)
    errors = validate_screenplay(screenplay)
    if errors:
        raise SystemExit("SCREENPLAY FAILED: " + "; ".join(errors))
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(screenplay, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"PASS: {screenplay['scene_count']} scenes / "
        f"{screenplay['estimated_duration_seconds']}s / "
        f"{screenplay['spoken_word_count']} words -> {target}"
    )


if __name__ == "__main__":
    main()
