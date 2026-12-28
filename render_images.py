"""Render a language's image prompt manifest through a ComfyUI server.

Usage: python render_images.py [en|it|de|hi]
"""

import json
import sys
from pathlib import Path

from comfyui_client import queue_image
from story_engine import LANGUAGES

LANGUAGE = sys.argv[1] if len(sys.argv) > 1 else "en"


def main():
    if LANGUAGE not in LANGUAGES:
        raise SystemExit(
            "Unsupported language. Choose: " + ", ".join(LANGUAGES)
        )

    manifest_path = (
        Path("output/images") / f"image_prompts_{LANGUAGE}.json"
    )
    if not manifest_path.exists():
        raise SystemExit(
            "Image prompt manifest not found. Run 'python main.py' first."
        )

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    output_dir = Path("output/rendered_images") / LANGUAGE
    for image in manifest["images"]:
        path = queue_image(
            image["prompt"],
            image["negative_prompt"],
            output_dir,
        )
        print(
            f"Rendered scene {image['scene_number']}: {path}"
        )

    print(f"Finished {manifest['image_count']} images for {LANGUAGE}.")


if __name__ == "__main__":
    main()
