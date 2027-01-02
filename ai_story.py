"""Write a new story with a free local model (Ollama).

  python ai_story.py            create daily_story.json for the place in $STORY
  python ai_story.py --apply    use that file instead of the handwritten story

If anything goes wrong the handwritten story stays in place.
"""
import json
import os
import random
import re
import sys
import urllib.request
from pathlib import Path

FILE = Path("daily_story.json")
MODEL = os.environ.get("STORY_MODEL", "qwen2.5:7b")
NAMES = {"it": "Italian", "de": "German", "hi": "Hindi (Devanagari script only)"}

# What the 3D video really shows, shot by shot. The text must match it.
PLACES = {
    "ospedale": ("an old hospital at night", "a ghostly nurse who glides without walking", "an empty wheelchair"),
    "cantina": ("a brick cellar with one light bulb", "a giant spider with red eyes", "an old doll"),
    "supermercato": ("a closed supermarket at night", "a shop mannequin that moves in jerks", "an empty shopping cart"),
    "lago": ("a wooden dock by a lake house at night", "a pale drowned figure with long black hair", "an empty boat"),
}


def prompt_for(place, twist):
    where, monster, thing = PLACES[place]
    return f"""Write a short original horror story in Italian for a 60 second video.
Place: {where}. One main character. Exactly six scenes, one per shot:
1. the character arrives. 2. {thing} moves on its own. 3. the character looks closely at {thing} and finds something strange.
4. {monster} appears. 5. the character runs away and it comes closer. 6. a final shocking twist about {twist}.
Each shot is 14 to 22 words. Simple spoken Italian, no gore, no emoji, no other monsters.
Return only JSON: {{"title": "...", "scenes": ["...", "...", "...", "...", "...", "..."]}}"""


def ask(prompt):
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "format": "json",
                       "options": {"temperature": 0.8, "num_predict": 1500}}).encode()
    request = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.loads(json.load(response)["response"])


def valid(story, language):
    if not isinstance(story, dict) or not isinstance(story.get("title"), str):
        return False
    scenes = story.get("scenes")
    if not story["title"].strip() or not isinstance(scenes, list) or len(scenes) != 6:
        return False
    if not all(isinstance(s, str) and 50 <= len(s) <= 170 for s in scenes):
        return False
    if len(set(scenes)) != 6:
        return False
    text = " ".join(scenes)
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff\u0400-\u04ff\u0600-\u06ff]", text):
        return False  # Chinese, Cyrillic or Arabic leaking into the text
    hindi = len(re.findall(r"[\u0900-\u097f]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return hindi > 200 and latin == 0 if language == "hi" else hindi == 0


def attempt(prompt, language):
    for _ in range(3):
        story = ask(prompt)
        if valid(story, language):
            return story
        print(f"Testo {language} scartato, riprovo.")
    raise ValueError("nessun testo valido in " + language)


def create(place):
    twist = random.choice(["the character's own voice", "the time", "a photograph", "a phone call",
                           "who is really trapped", "a name written somewhere"])
    stories = {"it": attempt(prompt_for(place, twist), "it")}
    source = json.dumps(stories["it"], ensure_ascii=False)
    for language in ("de", "hi"):
        stories[language] = attempt(
            f"Translate this horror story into natural {NAMES[language]}. Keep six scenes, "
            f"each short. Return only JSON with the same keys.\n{source}", language)
    FILE.write_text(json.dumps({"place": place, "stories": stories}, ensure_ascii=False, indent=2),
                    encoding="utf-8")


def apply(place):
    if not FILE.exists():
        print("Nessuna storia nuova: uso quella pronta.")
        return
    data = json.loads(FILE.read_text(encoding="utf-8"))
    if data["place"] != place:
        return
    new = {language: (s["title"], s["scenes"]) for language, s in data["stories"].items()}
    with open("stories.py", "a", encoding="utf-8") as file:
        file.write(f"\nSTORIES[{place!r}] = {new!r}\n")
    print("Uso la storia nuova:", new["it"][0])


if __name__ == "__main__":
    place = os.environ.get("STORY", "")
    if "--apply" in sys.argv:
        apply(place)
    elif place in PLACES:
        try:
            create(place)
            print(FILE.read_text(encoding="utf-8"))
        except Exception as error:  # never block the video because of the story
            print("Storia automatica non riuscita:", error)
    else:
        print("Per questo luogo uso la storia pronta.")
