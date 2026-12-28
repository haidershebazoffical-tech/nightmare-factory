import json
from pathlib import Path

CHARACTERS = {
    "daniel": {
        "id": "CHAR_001",
        "name": "Daniel",
        "age": 22,
        "gender": "male",
        "appearance": {
            "hair": "short messy black cuboid hair, consistent silhouette",
            "eyes": "dark brown square expressive eyes",
            "skin": "medium warm complexion",
            "build": "average stylized blocky Roblox avatar proportions",
            "face": "simple square face with expressive block-style eyebrows and mouth"
        },
        "clothing": {
            "top": "dark charcoal grey hoodie",
            "bottom": "black straight-leg trousers",
            "shoes": "dark low-top sneakers"
        },
        "personality": ["quiet", "curious", "nervous", "brave when necessary"],
        "visual_style": "polished Roblox-inspired 3D machinima, blocky low-poly avatar",
        "color_palette": ["charcoal grey", "midnight blue", "muted brown", "cold white"],
        "consistency_rules": [
            "Keep the exact same square head and blocky body proportions in every shot.",
            "Keep short messy black cuboid hair and the same face design.",
            "Never change the dark charcoal hoodie, black trousers or dark sneakers.",
            "Keep the same skin tone, eye color, age and avatar scale.",
            "Use 3D Roblox-inspired geometry, never 2D illustration or photorealistic humans."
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
        f"{appearance['hair']}, {appearance['eyes']}, {appearance['skin']}, "
        f"{appearance['build']}, {appearance['face']}; wearing "
        f"{clothing['top']}, {clothing['bottom']}, {clothing['shoes']}. "
        f"Style: {character['visual_style']}. "
        "Identical avatar model, face, hair, outfit, scale and proportions in every scene."
    )


def main():
    output_dir = Path("output/characters")
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, character in CHARACTERS.items():
        result = {"character": character, "image_prompt": create_character_prompt(character)}
        filename = output_dir / f"{name}.json"
        filename.write_text(json.dumps(result, ensure_ascii=False, indent=4), encoding="utf-8")
        print(f"Character created: {name}")


if __name__ == "__main__":
    main()
