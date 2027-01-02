"""Local, optional Ollama story writer. No paid API or external inference."""
import json
import os
import urllib.request
from pathlib import Path
from auto_story import daily_story

LANGS = ("en", "it", "de", "hi")
PATH = Path("output/daily_story.json")

def validate(data):
    if not isinstance(data, dict):
        raise ValueError("Expected object")
    for lang in LANGS:
        item = data.get(lang)
        if not isinstance(item, dict) or not isinstance(item.get("title"), str) or not item["title"].strip():
            raise ValueError("Missing title: " + lang)
        scenes = item.get("scenes")
        if not isinstance(scenes, list) or len(scenes) != 6:
            raise ValueError("Expected six scenes: " + lang)
        for scene in scenes:
            if not isinstance(scene, dict) or not isinstance(scene.get("narration"), str) or not scene["narration"].strip():
                raise ValueError("Invalid narration: " + lang)
            if not isinstance(scene.get("visual"), str) or not scene["visual"].strip():
                raise ValueError("Invalid visual: " + lang)
    return data

def generate(day):
    prompt = """Write an original short supernatural horror story in six sequential scenes.
Choose a distinct setting for each story, such as a forest, school, abandoned station, apartment or museum. Describe concrete visible actions, objects and camera framing for each scene. Do not reuse the same corridor plot.
Use one protagonist, a clear hook, escalating tension and a twist. No gore.
Return JSON with keys en,it,de,hi. Each value has title and scenes (six objects
with narration and visual). Translate the SAME story into natural English,
Italian, German and Hindi. Visual descriptions must be in English and identical
across languages. Keep each narration concise. Story seed date: """ + day
    setting = os.environ.get("STORY", "")
    if setting:
        prompt += ("\nThe rendered setting is " + setting +
                   ". Set all six scenes in this location. Use only its available props: "
                   "ospedale: hospital beds and chair; cantina: cellar and doll; "
                   "supermercato: supermarket and shopping cart; lago: lake dock and boat; "
                   "scuola: classroom and board; bosco: forest and friend; "
                   "corridoio: corridor and doors. Follow this sequence: arrival, "
                   "object moves, inspection, monster appears, escape, jump scare. "
                   "Keep the narration consistent with these visible events.")
    body = json.dumps({"model": os.environ.get("STORY_MODEL", "qwen2.5:3b"),
        "prompt": prompt, "stream": False, "format": "json",
        "options": {"temperature": 0.9, "num_predict": 3500}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as response:
        result = json.load(response)
    return validate(json.loads(result["response"]))

def fallback(day):
    data = {}
    for lang in LANGS:
        s = daily_story(lang, day)
        data[lang] = {"title": s["title"], "scenes": [
            {"narration": line, "visual": visual} for line, visual in s["scenes"]]}
    return validate(data)

def main():
    day = os.environ["AUTO_STORY_DATE"]
    try:
        data = generate(day)
        print("Local AI story generated and validated")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Local AI unavailable or invalid; using offline fallback:", exc)
        if os.environ.get("REQUIRE_ORIGINAL_STORY") == "1":
            raise RuntimeError("Original AI story unavailable; refusing repeated fallback") from exc
        data = fallback(day)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()
