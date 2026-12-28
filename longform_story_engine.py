"""Long-form horror story source: four localized 4-minute episodes.

Each language has its own narration. Scene timing is explicit and continuous.
This module is deterministic and offline; it does not call translation or LLM APIs.
"""
from __future__ import annotations

LANGUAGES = {
    "en": {
        "title": "THE HOUSE THAT KNOCKED FROM BELOW",
        "scenes": [
            "Daniel inherited a narrow house on the edge of town. The solicitor warned him never to enter the locked cellar.",
            "The house had stood empty for twenty years. Neighbours said its previous owner vanished, leaving dinner untouched on the table.",
            "On his first night, Daniel heard three knocks beneath the bedroom floor. He blamed the pipes and turned up the radio.",
            "The knocking returned at exactly 2:17. This time, it followed him from room to room, always coming from underneath.",
            "In the kitchen, he found muddy footprints leading to the cellar door. They began in the middle of the clean floor.",
            "A note was pinned to the handle: If something knocks, do not knock back. The handwriting looked exactly like his.",
            "Daniel called the solicitor. The line crackled, and a tired voice answered, asking why Daniel had called from the cellar.",
            "He looked at his phone. It showed no call in progress, yet the voice continued speaking from the receiver.",
            "At sunrise, he examined the cellar door. Fresh scratches marked the inside, as if someone had spent years trying to escape.",
            "Behind a loose floorboard, Daniel discovered a photograph of the house. A small boy stood at the upstairs window.",
            "The boy had Daniel's face. On the back, someone had written a date: tomorrow, followed by the words, do not sleep.",
            "That evening, Daniel pushed a wardrobe against the cellar door. He placed a chair beneath the handle and waited.",
            "At 2:17, three knocks sounded from below. Then a fourth came from inside the wardrobe behind him.",
            "The wardrobe shifted an inch. A whisper slipped through the wood, using Daniel's childhood nickname, a name nobody here could know.",
            "He ran upstairs and locked himself in the bathroom. The mirror showed the hallway behind him, though the bathroom door was shut.",
            "In the reflection, the cellar door slowly opened. A wet hand reached out and pointed toward the bathroom mirror.",
            "Daniel covered the glass with a towel. From the other side, something scratched the exact rhythm of his heartbeat.",
            "His phone lit up with a message from his own number: You have to let me out before you become me.",
            "The house lights flickered. Every door opened at once, revealing the same narrow staircase descending into darkness.",
            "At the bottom stood the missing owner, holding the photograph. His face was Daniel's, only older, exhausted, and silently pleading.",
            "The older man raised one finger to his lips. Behind Daniel, the bathroom lock clicked open by itself.",
            "Daniel finally understood the warning. The knocks were not coming from a prisoner below; they were coming from his future self.",
            "The older Daniel mouthed one last word: Run. Then the mirror cracked, and something wearing Daniel's face stepped through.",
            "By morning, the house was empty again. A new solicitor's letter waited outside, addressed to Daniel, dated twenty years earlier."
        ],
    },
    "it": {
        "title": "LA CASA CHE BUSSAVA DAL SOTTOSUOLO",
        "scenes": [
            "Daniel aveva ereditato una casa stretta ai margini della città. Il notaio lo aveva avvertito: non doveva mai entrare nella cantina chiusa.",
            "La casa era disabitata da vent'anni. I vicini raccontavano che il precedente proprietario era scomparso, lasciando la cena intatta sul tavolo.",
            "La prima notte Daniel sentì tre colpi provenire da sotto il pavimento della camera. Diede la colpa ai tubi e accese la radio.",
            "I colpi tornarono esattamente alle 2:17. Questa volta lo seguirono da una stanza all'altra, arrivando sempre da sotto i suoi piedi.",
            "In cucina trovò impronte infangate dirette verso la porta della cantina. Cominciavano proprio al centro del pavimento perfettamente pulito.",
            "Sul pomello era attaccato un biglietto: Se senti bussare, non rispondere. La calligrafia era identica alla sua.",
            "Daniel chiamò il notaio. La linea gracchiò e una voce stanca rispose chiedendogli perché stesse telefonando dalla cantina.",
            "Guardò il telefono. Non risultava nessuna chiamata in corso, eppure la voce continuava a parlare dall'altoparlante.",
            "All'alba esaminò la porta della cantina. Graffi recenti segnavano il lato interno, come se qualcuno avesse tentato di uscire per anni.",
            "Dietro una tavola allentata trovò una fotografia della casa. Un bambino piccolo era fermo davanti alla finestra del piano superiore.",
            "Quel bambino aveva il volto di Daniel. Sul retro qualcuno aveva scritto la data di domani e aggiunto: non dormire.",
            "Quella sera Daniel spinse un armadio contro la porta della cantina. Mise una sedia sotto la maniglia e aspettò.",
            "Alle 2:17 arrivarono tre colpi dal basso. Poi un quarto colpo risuonò dall'interno dell'armadio alle sue spalle.",
            "L'armadio si spostò di pochi centimetri. Una voce sussurrò attraverso il legno il soprannome che Daniel aveva da bambino.",
            "Daniel corse al piano superiore e si chiuse in bagno. Lo specchio mostrava il corridoio alle sue spalle, anche se la porta era chiusa.",
            "Nel riflesso, la porta della cantina si aprì lentamente. Una mano bagnata apparve e indicò direttamente lo specchio del bagno.",
            "Daniel coprì il vetro con un asciugamano. Dall'altra parte qualcosa grattò seguendo esattamente il ritmo del suo battito cardiaco.",
            "Il telefono si illuminò con un messaggio dal suo stesso numero: Devi liberarmi prima che tu diventi me.",
            "Le luci della casa tremolarono. Tutte le porte si spalancarono insieme, mostrando la stessa scala stretta che scendeva nel buio.",
            "In fondo c'era il proprietario scomparso, con la fotografia in mano. Aveva il volto di Daniel, ma era più vecchio e terrorizzato.",
            "L'uomo più anziano portò un dito alle labbra. Alle spalle di Daniel, la serratura del bagno scattò da sola.",
            "Daniel capì finalmente l'avvertimento. I colpi non provenivano da un prigioniero sotterraneo, ma da una versione futura di sé.",
            "Il Daniel anziano pronunciò un'ultima parola senza voce: Scappa. Poi lo specchio si incrinò e qualcosa con il suo volto ne uscì.",
            "Al mattino la casa era di nuovo vuota. Fuori dalla porta c'era una lettera del notaio indirizzata a Daniel, datata vent'anni prima."
        ],
    },
    "de": {
        "title": "DAS HAUS, DAS VON UNTEN KLOPFTE",
        "scenes": [
            "Daniel erbte ein schmales Haus am Stadtrand. Der Notar warnte ihn davor, jemals den verschlossenen Keller zu betreten.",
            "Das Haus hatte zwanzig Jahre leer gestanden. Nachbarn erzählten, der frühere Besitzer sei verschwunden und habe sein Abendessen stehen lassen.",
            "In seiner ersten Nacht hörte Daniel drei Schläge unter dem Schlafzimmerboden. Er gab den Rohren die Schuld und schaltete das Radio ein.",
            "Um genau 2:17 Uhr kehrten die Schläge zurück. Diesmal folgten sie ihm von Zimmer zu Zimmer und kamen immer von unten.",
            "In der Küche entdeckte er schlammige Fußspuren zur Kellertür. Sie begannen mitten auf dem vollkommen sauberen Boden.",
            "Am Griff hing ein Zettel: Wenn etwas klopft, klopfe nicht zurück. Die Handschrift sah genauso aus wie seine eigene.",
            "Daniel rief den Notar an. Die Leitung knackte, und eine müde Stimme fragte, warum Daniel aus dem Keller anrufe.",
            "Er sah auf sein Handy. Es zeigte kein laufendes Gespräch, doch die Stimme sprach weiter aus dem Lautsprecher.",
            "Bei Sonnenaufgang untersuchte er die Kellertür. Frische Kratzer auf der Innenseite sahen aus, als hätte jemand jahrelang hinauswollen.",
            "Hinter einer lockeren Diele fand Daniel ein Foto des Hauses. Ein kleiner Junge stand am Fenster im oberen Stockwerk.",
            "Der Junge hatte Daniels Gesicht. Auf der Rückseite stand das morgige Datum und darunter: Schlaf nicht.",
            "Am Abend schob Daniel einen Schrank vor die Kellertür. Er klemmte einen Stuhl unter den Griff und wartete.",
            "Um 2:17 Uhr klopfte es dreimal von unten. Dann kam ein vierter Schlag aus dem Schrank hinter ihm.",
            "Der Schrank bewegte sich ein Stück. Durch das Holz flüsterte eine Stimme Daniels Kindheits-Spitznamen, den hier niemand kennen konnte.",
            "Er rannte nach oben und schloss sich im Badezimmer ein. Der Spiegel zeigte den Flur hinter ihm, obwohl die Tür geschlossen war.",
            "Im Spiegelbild öffnete sich langsam die Kellertür. Eine nasse Hand erschien und zeigte direkt auf den Badezimmerspiegel.",
            "Daniel bedeckte das Glas mit einem Handtuch. Von der anderen Seite kratzte etwas exakt im Rhythmus seines Herzschlags.",
            "Sein Handy leuchtete auf. Eine Nachricht von seiner eigenen Nummer lautete: Lass mich heraus, bevor du zu mir wirst.",
            "Die Lichter flackerten. Jede Tür öffnete sich gleichzeitig und gab dieselbe schmale Treppe frei, die in die Dunkelheit führte.",
            "Unten stand der verschwundene Besitzer mit dem Foto in der Hand. Sein Gesicht war Daniels, nur älter, erschöpft und verzweifelt.",
            "Der ältere Mann legte einen Finger an die Lippen. Hinter Daniel klickte das Badezimmerschloss von selbst auf.",
            "Jetzt verstand Daniel die Warnung. Die Schläge kamen nicht von einem Gefangenen unter dem Haus, sondern von seinem zukünftigen Ich.",
            "Der ältere Daniel formte ein letztes Wort: Lauf. Dann bekam der Spiegel Risse, und etwas mit Daniels Gesicht trat hindurch.",
            "Am Morgen war das Haus wieder leer. Vor der Tür lag ein neuer Brief des Notars an Daniel, datiert zwanzig Jahre zuvor."
        ],
    },
    "hi": {
        "title": "वह घर जो नीचे से दस्तक देता था",
        "scenes": [
            "डैनियल को शहर के किनारे एक संकरा घर विरासत में मिला। वकील ने चेतावनी दी कि बंद तहखाने में कभी मत जाना।",
            "वह घर बीस साल से खाली था। पड़ोसियों ने कहा कि पिछला मालिक रात का खाना मेज़ पर छोड़कर गायब हो गया था।",
            "पहली रात डैनियल ने अपने कमरे के फर्श के नीचे तीन दस्तकें सुनीं। उसने सोचा पाइप होंगे और रेडियो चला दिया।",
            "ठीक 2:17 बजे दस्तकें फिर सुनाई दीं। इस बार वे एक कमरे से दूसरे कमरे तक उसका पीछा करती रहीं।",
            "रसोई में उसे कीचड़ भरे पैरों के निशान तहखाने के दरवाज़े तक जाते मिले। वे साफ़ फर्श के बीच से शुरू होते थे।",
            "कुंडी पर एक पर्ची लगी थी: अगर कोई दस्तक दे, तो जवाब मत देना। लिखावट बिल्कुल डैनियल जैसी थी।",
            "डैनियल ने वकील को फ़ोन किया। आवाज़ टूटने लगी और एक थकी हुई आवाज़ ने पूछा कि वह तहखाने से क्यों बोल रहा है।",
            "उसने मोबाइल देखा। कोई कॉल चालू नहीं थी, फिर भी आवाज़ स्पीकर से लगातार आती रही।",
            "सुबह उसने तहखाने का दरवाज़ा देखा। अंदर की तरफ़ नए खरोंच थे, जैसे कोई सालों से बाहर निकलने की कोशिश कर रहा हो।",
            "ढीली लकड़ी के नीचे उसे घर की एक तस्वीर मिली। ऊपर की खिड़की में एक छोटा लड़का खड़ा था।",
            "उस लड़के का चेहरा डैनियल जैसा था। पीछे कल की तारीख लिखी थी और साथ में लिखा था: सोना मत।",
            "शाम को डैनियल ने अलमारी तहखाने के दरवाज़े के सामने लगा दी। उसने कुंडी के नीचे कुर्सी फँसाई और इंतज़ार किया।",
            "2:17 बजे नीचे से तीन दस्तकें आईं। फिर चौथी दस्तक उसके पीछे रखी अलमारी के अंदर से सुनाई दी।",
            "अलमारी थोड़ी खिसकी। लकड़ी के पार किसी ने उसका बचपन का नाम फुसफुसाया, जिसे यहाँ कोई नहीं जान सकता था।",
            "वह ऊपर भागा और बाथरूम में बंद हो गया। आईने में उसके पीछे गलियारा दिख रहा था, जबकि दरवाज़ा बंद था।",
            "परछाईं में तहखाने का दरवाज़ा धीरे-धीरे खुला। एक गीला हाथ बाहर आया और बाथरूम के आईने की ओर इशारा किया।",
            "डैनियल ने आईने को तौलिये से ढक दिया। दूसरी तरफ़ से कोई चीज़ उसके दिल की धड़कन की लय में खरोंचने लगी।",
            "मोबाइल पर उसी के नंबर से संदेश आया: मुझे बाहर निकालो, इससे पहले कि तुम मेरे जैसे बन जाओ।",
            "घर की बत्तियाँ झपकने लगीं। सारे दरवाज़े एक साथ खुल गए और हर जगह अँधेरे में उतरती वही सीढ़ियाँ दिखीं।",
            "नीचे गायब हुआ मालिक तस्वीर पकड़े खड़ा था। उसका चेहरा डैनियल जैसा था, बस ज़्यादा बूढ़ा और थका हुआ।",
            "बूढ़े आदमी ने होंठों पर उँगली रखी। डैनियल के पीछे बाथरूम का ताला अपने आप खुल गया।",
            "अब डैनियल समझ गया। दस्तकें तहखाने के कैदी से नहीं, बल्कि उसके भविष्य के रूप से आ रही थीं।",
            "बूढ़े डैनियल ने आख़िरी शब्द कहा: भागो। फिर आईना टूट गया और डैनियल के चेहरे वाली कोई चीज़ बाहर आ गई।",
            "सुबह घर फिर खाली था। दरवाज़े के बाहर वकील का नया ख़त पड़ा था, डैनियल के नाम और बीस साल पुरानी तारीख़ के साथ।"
        ],
    },
}

VISUALS = [
    "Establishing shot of an isolated narrow house at the edge of a town, overcast dusk, cinematic horror lighting.",
    "Abandoned dining room with untouched dinner, dust in the air, slow camera push.",
    "Young man awake in a dark bedroom, floorboards subtly vibrating, practical moonlight.",
    "Empty hallway, unseen knocks travelling beneath floorboards, slow tracking shot.",
    "Muddy footprints appearing across a spotless kitchen floor toward a locked cellar.",
    "Close-up of a handwritten warning pinned to an old cellar handle.",
    "Young man holding a phone in a dim room, unsettling voice implied, shallow depth of field.",
    "Extreme close-up of phone screen showing no active call, cold blue light.",
    "Cellar door covered in fresh scratches on its inner surface, low angle.",
    "Old photograph discovered beneath a loose floorboard, dust falling into frame.",
    "Photograph of a boy in an upstairs window, uncanny resemblance to the protagonist.",
    "Wardrobe pushed against cellar door, chair wedged under handle, tense wide shot.",
    "Dark cellar door as three impacts shake dust from the frame.",
    "Wardrobe shifting by itself in a dark bedroom, narrow beam of light.",
    "Bathroom mirror reflecting a hallway that should not be visible, locked door in foreground.",
    "Wet hand emerging from a dark cellar doorway, pointing toward camera.",
    "Towel covering a mirror, subtle movement and scratching from behind the fabric.",
    "Phone displaying a disturbing message from the protagonist's own number.",
    "All doors standing open, identical staircase descending into darkness, impossible geometry.",
    "Older double of the protagonist standing at the bottom of the stairs, holding a photograph.",
    "Close-up of older man's finger against his lips, bathroom lock turning behind protagonist.",
    "Protagonist connecting the clues, shadow of a second figure aligning with his body.",
    "Mirror cracking as a duplicate silhouette steps through, dramatic backlight.",
    "Empty house at dawn, sealed cellar door, old solicitor letter on the doorstep.",
]


def generate_story(language: str) -> dict:
    if language not in LANGUAGES:
        raise ValueError("Unsupported language: " + language)
    source = LANGUAGES[language]
    if len(source["scenes"]) != 24:
        raise ValueError("Long-form story must contain exactly 24 scenes")
    scenes = []
    for index, (narration, visual) in enumerate(zip(source["scenes"], VISUALS), start=1):
        scenes.append({
            "scene": index,
            "start": (index - 1) * 10,
            "end": index * 10,
            "narration": narration,
            "visual_prompt": visual,
            "beat": ("setup", "discovery", "escalation", "reveal")[min(3, (index - 1) // 6)],
        })
    return {
        "title": source["title"],
        "language": language,
        "duration_seconds": 240,
        "visual_style": "cinematic 3D horror animation",
        "story_id": "the-house-that-knocked-from-below",
        "scenes": scenes,
        "production_note": "Original localized long-form script; 24 scenes x 10 seconds. Narration timing must be checked against generated speech before rendering.",
    }
