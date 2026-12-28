import json
from pathlib import Path

from story_engine import generate_story
from character_generator import get_character, create_character_prompt
from roblox_prompt_engine import build_roblox_scene_prompt, scene_direction


def generate_scenes(language="en"):
    story = generate_story(language)
    character = get_character("CHAR_001")
    character_prompt = create_character_prompt(character)

    result = {
        "project": "NIGHTMARE FACTORY AI",
        "title": story["title"],
        "language": language,
        "duration": story["duration_seconds"],
        "format": "vertical_9_16",
        "style": "polished Roblox-inspired cinematic 3D horror machinima",
        "character": character["name"],
        "character_id": character["id"],
        "scenes": [],
    }

    for scene in story["scenes"]:
        index = scene["scene"]
        direction = scene_direction(index)
        result["scenes"].append({
            "scene_number": index,
            "start": scene["start"],
            "end": scene["end"],
            "duration": scene["end"] - scene["start"],
            "narration": scene["narration"],
            "character_description": character_prompt,
            "visual_prompt": build_roblox_scene_prompt(scene, character_prompt, index),
            "camera": direction["camera"],
            "camera_motion": direction["camera_motion"],
            "animation": [direction["animation"], "natural blinking", "subtle breathing and weight shifts"],
            "environment": direction["environment"],
            "lighting": direction["lighting"],
            "mood": direction["mood"],
            "continuity_id": "daniel_apartment_night_v1",
            "character_id": character["id"],
        })

    return result


def main():
    output_dir = Path("output/scenes")
    output_dir.mkdir(parents=True, exist_ok=True)
    for language in ["en", "hi", "it", "de"]:
        scenes = generate_scenes(language)
        filename = output_dir / f"scenes_{language}.json"
        filename.write_text(json.dumps(scenes, ensure_ascii=False, indent=4), encoding="utf-8")
        print(f"Generated {len(scenes['scenes'])} detailed Roblox scenes: {language}")


if __name__ == "__main__":
    main()
