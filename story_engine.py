import json
from pathlib import Path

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
            ("Raat ke theek teen baje the. Daniel apne apartment mein bilkul akela tha. Har kamra andhere mein dooba hua tha aur ghadi ruk chuki thi.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("Achanak uska phone lakdi ki mez par zor se kaanpne laga. Ghanti ruki, phir dobara baji, jaise koi baar baar call kar raha ho.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Screen par Daniel ka apna number dikh raha tha. Woh hairaan hokar phone ko dekhta raha, lekin ghanti lagataar bajti rahi.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Usne phone uthaya. Pehle sirf saansein sunai diin. Phir uski apni awaaz boli: Daniel, peeche bilkul mat mudna.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Daniel bilkul jam gaya. Phone par awaaz ulti ginti karne lagi, lekin wahi numbers uske kaan ke paas bhi phusphusaye ja rahe the.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Phone par aakhri message aaya: Main tumhare bilkul peeche hoon. Call abhi bhi chal rahi thi. Tabhi kisi thande haath ne uska kandha chhua.",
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


def generate_story(language):
    if language not in LANGUAGES:
        raise ValueError("Unsupported language: " + language)

    story = LANGUAGES[language]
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
