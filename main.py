"""Single entry point for generating Nightmare Factory story assets."""

import json
from pathlib import Path

from character_generator import CHARACTERS, create_character_prompt
from scene_generator import generate_scenes
from story_engine import LANGUAGES, generate_story

OUTPUT_DIR = Path("output")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def run():
    """Generate character, story, and scene JSON files for every language."""
    for name, character in CHARACTERS.items():
        write_json(
            OUTPUT_DIR / "characters" / f"{name}.json",
            {
                "character": character,
                "image_prompt": create_character_prompt(character),
            },
        )

    for language in LANGUAGES:
        story = generate_story(language)
        scenes = generate_scenes(language)
        write_json(OUTPUT_DIR / "stories" / f"story_{language}.json", story)
        write_json(OUTPUT_DIR / "scenes" / f"scenes_{language}.json", scenes)
        print(f"Generated {len(story['scenes'])} story scenes and "
              f"{len(scenes['scenes'])} animation scenes: {language}")

    print("NIGHTMARE FACTORY: generation complete.")


if __name__ == "__main__":
    run()
