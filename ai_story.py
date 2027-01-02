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
Setting: a blocky 3D horror corridor, suitable for a simple existing renderer.
Use one protagonist, a clear hook, escalating tension and a twist. No gore.
Return JSON with keys en,it,de,hi. Each value has title and scenes (six objects
with narration and visual). Translate the SAME story into natural English,
Italian, German and Hindi. Visual descriptions must be in English and identical
across languages. Keep each narration concise. Story seed date: """ + day
    body = json.dumps({"model": os.environ.get("STORY_MODEL", "qwen2.5:3b"),
        "prompt": prompt, "stream": False, "format": "json",
        "options": {"temperature": 0.8, "num_predict": 3500}}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as response:
        result = json.load(response)
    return validate(json.loads(result["response"]))

def fallback(day):
    data = {}
    for lang in ("it", "de", "hi"):
        s = daily_story(lang, day)
        data[lang] = {"title": s["title"], "scenes": [
            {"narration": line, "visual": visual} for line, visual in s["scenes"]]}
    # English fallback is the existing Daniel story, not a translation.
    from story_engine import LANGUAGES
    s = LANGUAGES["en"]
    data["en"] = {"title": s["title"], "scenes": [
        {"narration": line, "visual": visual} for line, visual in s["scenes"]]}
    return validate(data)

def main():
    day = os.environ["AUTO_STORY_DATE"]
    try:
        data = generate(day)
        print("Local AI story generated and validated")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Local AI unavailable or invalid; using offline fallback:", exc)
        data = fallback(day)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()
