import json
from pathlib import Path

LANGUAGES = {
    "en": {
        "title": "Never Answer at 3 AM",
        "scenes": [
            ("It was exactly three in the morning. Daniel was home alone.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("Suddenly, his phone began to ring.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("The caller ID showed his own phone number.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("He answered. A familiar voice whispered: Don't turn around.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("It was his own voice. But he wasn't speaking.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Then his phone received a message: I'm already behind you.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "hi": {
        "title": "Raat Ke 3 Baje Phone Mat Uthana",
        "scenes": [
            ("Raat ke theek teen baje the. Daniel ghar mein akela tha.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("Achanak uska phone bajne laga.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Screen par uska apna phone number dikh raha tha.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Usne phone uthaya. Ek awaaz boli: Peeche mat mudna.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Woh uski apni awaaz thi. Lekin woh bol nahi raha tha.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Tabhi message aaya: Main tumhare peeche hi hoon.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "it": {
        "title": "Non Rispondere Alle 3 Di Notte",
        "scenes": [
            ("Erano esattamente le tre di notte. Daniel era solo in casa.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("All'improvviso, il suo telefono iniziò a squillare.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Sul display appariva il suo stesso numero.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Rispose. Una voce familiare sussurrò: Non voltarti.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Era la sua voce. Ma lui non stava parlando.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Poi arrivò un messaggio: Sono già dietro di te.",
             "Phone screen displays a terrifying message. A dark silhouette stands behind Daniel.")
        ]
    },
    "de": {
        "title": "Geh Um 3 Uhr Nachts Nicht Ans Telefon",
        "scenes": [
            ("Es war genau drei Uhr nachts. Daniel war allein zu Hause.",
             "Daniel sits alone in a dark bedroom. A digital clock shows 3:00 AM."),
            ("Plötzlich begann sein Handy zu klingeln.",
             "A smartphone vibrates on a wooden desk in a dark room."),
            ("Auf dem Display stand seine eigene Telefonnummer.",
             "Close-up of a phone screen displaying an incoming call from Daniel."),
            ("Er ging ran. Eine vertraute Stimme flüsterte: Dreh dich nicht um.",
             "Daniel holds the phone to his ear. A shadow appears behind him."),
            ("Es war seine eigene Stimme. Aber er sprach nicht.",
             "A terrified young man stares into the darkness behind his shoulder."),
            ("Dann kam eine Nachricht: Ich stehe bereits hinter dir.",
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
        "visual_style": "2D cinematic horror animation",
        "scenes": []
    }

    for index, (narration, visual) in enumerate(
        story["scenes"], start=1
    ):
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
