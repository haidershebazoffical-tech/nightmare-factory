
import json
from pathlib import Path

from story_engine import generate_story
from character_generator import get_character, create_character_prompt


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
        "style": "cinematic 2D horror animation",
        "character": character["name"],
        "scenes": []
    }

    for scene in story["scenes"]:
        scene_data = {
            "scene_number": scene["scene"],
            "start": scene["start"],
            "end": scene["end"],
            "duration": scene["end"] - scene["start"],
            "narration": scene["narration"],
            "character_description": character_prompt,
            "visual_prompt": (
                scene["visual_prompt"]
                + " Character consistency: "
                + character_prompt
            ),
            "camera": "cinematic slow camera movement",
            "animation": [
                "subtle character movement",
                "natural blinking",
                "atmospheric lighting",
                "slow background movement"
            ],
            "sound_effects": [
                "dark ambient atmosphere",
                "subtle suspense sound"
            ]
        }

        result["scenes"].append(scene_data)

    return result


def main():
    output_dir = Path("output/scenes")
    output_dir.mkdir(parents=True, exist_ok=True)

    for language in ["en", "hi", "it", "de"]:
        scenes = generate_scenes(language)

        filename = output_dir / f"scenes_{language}.json"

        with filename.open("w", encoding="utf-8") as file:
            json.dump(
                scenes,
                file,
                ensure_ascii=False,
                indent=4
            )

        print(f"Generated {len(scenes['scenes'])} scenes: {language}")


if __name__ == "__main__":
    main()
