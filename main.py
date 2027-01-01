"""Single entry point for generating Nightmare Factory production assets."""

import json
from pathlib import Path

from character_generator import CHARACTERS, create_character_prompt
from image_prompt_generator import generate_image_prompts
from scene_generator import generate_scenes
from story_engine import generate_story, story_languages

OUTPUT_DIR = Path("output")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def run():
    """Generate character, story, scene, and image-prompt JSON files."""
    for name, character in CHARACTERS.items():
        write_json(
            OUTPUT_DIR / "characters" / f"{name}.json",
            {
                "character": character,
                "image_prompt": create_character_prompt(character),
            },
        )

    for language in story_languages():
        story = generate_story(language)
        scenes = generate_scenes(language)
        image_prompts = generate_image_prompts(language)

        write_json(OUTPUT_DIR / "stories" / f"story_{language}.json", story)
        write_json(OUTPUT_DIR / "scenes" / f"scenes_{language}.json", scenes)
        write_json(
            OUTPUT_DIR / "images" / f"image_prompts_{language}.json",
            image_prompts,
        )
        print(
            f"Generated {len(story['scenes'])} story scenes, "
            f"{len(scenes['scenes'])} animation scenes and "
            f"{image_prompts['image_count']} image prompts: {language}"
        )

    print("NIGHTMARE FACTORY: asset generation complete.")
    print("Image prompts are ready; connect an image provider to render PNGs.")


if __name__ == "__main__":
    run()
