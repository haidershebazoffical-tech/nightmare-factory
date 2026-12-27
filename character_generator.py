
import json
from pathlib import Path

CHARACTERS = {
    "daniel": {
        "id": "CHAR_001",
        "name": "Daniel",
        "age": 22,
        "gender": "male",
        "appearance": {
            "hair": "short, messy black hair",
            "eyes": "dark brown eyes",
            "skin": "medium complexion",
            "build": "average build",
            "face": "young face with expressive eyebrows"
        },
        "clothing": {
            "top": "dark grey hoodie",
            "bottom": "black trousers",
            "shoes": "dark sneakers"
        },
        "personality": [
            "quiet",
            "curious",
            "nervous",
            "brave when necessary"
        ],
        "visual_style": "cinematic 2D horror animation",
        "color_palette": [
            "charcoal grey",
            "dark blue",
            "muted brown",
            "cold white"
        ],
        "consistency_rules": [
            "Always use the same hairstyle.",
            "Never change the hoodie color.",
            "Keep the same facial features.",
            "Keep the same age and body proportions.",
            "Maintain the same 2D animation style."
        ]
    }
}


def get_character(character_id):
    for character in CHARACTERS.values():
        if character["id"] == character_id:
            return character
    raise ValueError("Character not found")


def create_character_prompt(character):
    appearance = character["appearance"]
    clothing = character["clothing"]

    return (
        f"{character['name']}, age {character['age']}, "
        f"{appearance['hair']}, {appearance['eyes']}, "
        f"{appearance['skin']}, {appearance['build']}, "
        f"{appearance['face']}, wearing "
        f"{clothing['top']}, {clothing['bottom']}, "
        f"{clothing['shoes']}. "
        f"Style: {character['visual_style']}. "
        "Keep character design consistent across every scene."
    )


def main():
    output_dir = Path("output/characters")
    output_dir.mkdir(parents=True, exist_ok=True)

    for name, character in CHARACTERS.items():
        result = {
            "character": character,
            "image_prompt": create_character_prompt(character)
        }

        filename = output_dir / f"{name}.json"

        with filename.open("w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)

        print(f"Character created: {name}")
        print(f"Image prompt: {result['image_prompt']}")


if __name__ == "__main__":
    main()
