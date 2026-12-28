"""Single entry point for generating Nightmare Factory production assets."""

import json
from pathlib import Path

from character_generator import CHARACTERS, create_character_prompt
from image_prompt_generator import generate_image_prompts
from longform_story_engine import generate_story as generate_longform_story
from production_manifest import build_shot_manifest
from scene_generator import generate_scenes
from story_engine import LANGUAGES, generate_story

OUTPUT_DIR = Path("output")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def run():
    """Generate short and long-form stories, scenes, prompts, and shot manifests."""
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
        longform_story = generate_longform_story(language)
        scenes = generate_scenes(language)
        image_prompts = generate_image_prompts(language)
        shot_manifest = build_shot_manifest(story, shot_seconds=5.0)
        longform_manifest = build_shot_manifest(longform_story, shot_seconds=5.0)

        write_json(OUTPUT_DIR / "stories" / f"story_{language}.json", story)
        write_json(OUTPUT_DIR / "stories" / f"longform_story_{language}.json", longform_story)
        write_json(OUTPUT_DIR / "scenes" / f"scenes_{language}.json", scenes)
        write_json(
            OUTPUT_DIR / "images" / f"image_prompts_{language}.json",
            image_prompts,
        )
        write_json(
            OUTPUT_DIR / "production" / "manifests" / f"manifest_{language}.json",
            shot_manifest,
        )
        write_json(
            OUTPUT_DIR / "production" / "manifests" / f"longform_manifest_{language}.json",
            longform_manifest,
        )
        print(
            f"Generated {len(story['scenes'])} short scenes, "
            f"{len(longform_story['scenes'])} long-form scenes, "
            f"{longform_manifest['shot_count']} long-form planned shots, "
            f"{image_prompts['image_count']} image prompts: {language}"
        )

    print("NIGHTMARE FACTORY: short and long-form assets generated.")
    print("Long-form scripts are 240-second plans; validate speech timing and render quality before release.")
    print("Image prompts are ready; connect an approved visual provider to render footage.")


if __name__ == "__main__":
    run()
