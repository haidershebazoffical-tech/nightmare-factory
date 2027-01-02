import json
import os
from pathlib import Path

from stories import STORIES

LANGUAGES = {
    "en": {
        "title": "Never Answer at 3 AM",
        "scenes": [
            ("At exactly three in the morning, Daniel was alone in his apartment. Every room was dark, and the hallway clock had stopped ticking.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("His phone suddenly rattled against the wooden nightstand. The ringing stopped, then started again, louder each time, as if someone refused to hang up.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("The screen showed Daniel's own number calling him. He stared at it, confused, while the phone kept vibrating against the wood.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("He finally answered. At first there was only breathing. Then his own voice whispered through the speaker: Daniel, whatever happens, do not turn around.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Daniel froze. The voice on the phone began counting down, but the same numbers were being whispered directly behind his ear.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("His phone lit up with one final message: I am already behind you. The call was still connected. Then a cold hand touched his shoulder.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "hi": {
        "title": "Raat Ke 3 Baje Phone Mat Uthana",
        "scenes": [
            ("रात के ठीक तीन बजे थे। डैनियल अपने अपार्टमेंट में बिल्कुल अकेला था। हर कमरा अँधेरे में डूबा था और घड़ी रुक चुकी थी।",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("अचानक उसका फ़ोन लकड़ी की मेज़ पर ज़ोर से काँपने लगा। घंटी रुकी, फिर दोबारा बजी, जैसे कोई बार बार कॉल कर रहा हो।",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("स्क्रीन पर डैनियल का अपना नंबर दिख रहा था। वह हैरान होकर फ़ोन को देखता रहा, लेकिन घंटी लगातार बजती रही।",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("उसने फ़ोन उठाया। पहले सिर्फ़ साँसें सुनाई दीं। फिर उसकी अपनी आवाज़ बोली: डैनियल, पीछे बिल्कुल मत मुड़ना।",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("डैनियल बिल्कुल जम गया। फ़ोन पर आवाज़ उल्टी गिनती करने लगी, लेकिन वही अंक उसके कान के पास भी फुसफुसाए जा रहे थे।",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("फ़ोन पर आख़िरी संदेश आया: मैं तुम्हारे बिल्कुल पीछे हूँ। कॉल अभी भी चल रही थी। तभी किसी ठंडे हाथ ने उसका कंधा छुआ।",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "it": {
        "title": "Non Rispondere Alle 3 Di Notte",
        "scenes": [
            ("Erano esattamente le tre di notte. Daniel era completamente solo nel suo appartamento. Ogni stanza era immersa nel buio e l'orologio del corridoio si era fermato.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("All'improvviso il telefono iniziò a vibrare sul comodino. La suoneria si fermò, poi ripartì ancora più forte, come se qualcuno non volesse riagganciare.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Sul display appariva il numero di Daniel. Era il suo stesso numero che lo stava chiamando. Rimase a fissarlo, mentre il telefono continuava a vibrare.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Alla fine rispose. All'inizio sentì soltanto un respiro. Poi la sua stessa voce sussurrò: Daniel, qualunque cosa succeda, non voltarti.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Daniel rimase immobile. La voce al telefono iniziò un conto alla rovescia, ma gli stessi numeri venivano sussurrati proprio dietro il suo orecchio.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Sul telefono apparve un ultimo messaggio: Sono già dietro di te. La chiamata era ancora attiva. Poi una mano gelida gli toccò la spalla.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "de": {
        "title": "Geh Um 3 Uhr Nachts Nicht Ans Telefon",
        "scenes": [
            ("Es war genau drei Uhr nachts. Daniel war ganz allein in seiner Wohnung. Jeder Raum lag im Dunkeln und die Uhr im Flur war stehen geblieben.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("Plötzlich vibrierte sein Handy heftig auf dem Nachttisch. Das Klingeln verstummte kurz und begann dann noch lauter, als würde jemand nicht aufgeben.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Auf dem Display erschien Daniels eigene Nummer. Er starrte verwirrt darauf, während das Handy weiter vibrierte und niemand den Anruf beendete.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Schließlich nahm er ab. Zuerst hörte er nur Atmen. Dann flüsterte seine eigene Stimme: Daniel, was auch passiert, dreh dich nicht um.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Daniel erstarrte. Die Stimme am Telefon begann rückwärts zu zählen, doch dieselben Zahlen flüsterte jemand direkt hinter seinem Ohr.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Auf seinem Handy erschien eine letzte Nachricht: Ich stehe bereits hinter dir. Das Gespräch lief noch. Dann berührte eine eiskalte Hand seine Schulter.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    }
}


def story_name():
    return os.environ.get("STORY") or "daniel"


def story_languages():
    return list(LANGUAGES if os.environ.get("AUTO_STORY_DATE") or story_name() == "daniel" else STORIES[story_name()])


def generate_story(language):
    if language not in story_languages():
        raise ValueError("Unsupported language: " + language)

    if os.environ.get("AUTO_STORY_DATE") and Path("output/daily_story.json").exists():
        data = json.loads(Path("output/daily_story.json").read_text(encoding="utf-8"))[language]
        story = {"title": data["title"], "scenes": [(s["narration"], s["visual"]) for s in data["scenes"]]}
    elif story_name() == "daniel":
        story = LANGUAGES[language]
    else:
        title, lines = STORIES[story_name()][language]
        story = {"title": title,
                 "scenes": [(line, f"Blocky 3D horror shot: {story_name()}") for line in lines]}
    if os.environ.get("AUTO_STORY_DATE") and not Path("output/daily_story.json").exists() and language != "en":
        from auto_story import daily_story
        story = daily_story(language, os.environ["AUTO_STORY_DATE"])
    result = {
        "title": story["title"],
        "language": language,
        "duration_seconds": 60,
        "visual_style": "cinematic 3D horror animation",
        "scenes": []
    }
    for index, (narration, visual) in enumerate(story["scenes"], start=1):
        result["scenes"].append({
            "scene": index,
            "start": (index - 1) * 10,
            "end": index * 10,
            "narration": narration,
            "visual_prompt": visual
        })
    return result


def main():
    output_dir = Path("output/stories")
    output_dir.mkdir(parents=True, exist_ok=True)
    for language in LANGUAGES:
        story = generate_story(language)
        filename = output_dir / f"story_{language}.json"
        with filename.open("w", encoding="utf-8") as file:
            json.dump(story, file, ensure_ascii=False, indent=4)
        print(f"Created: {filename}")
    print("\nNIGHTMARE FACTORY: Story generation complete!")


if __name__ == "__main__":
    main()
