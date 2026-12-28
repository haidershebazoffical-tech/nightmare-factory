"""Build consistent, provider-neutral image prompts for each story scene."""

from character_generator import create_character_prompt, get_character
from scene_generator import generate_scenes

NEGATIVE_PROMPT = (
    "photorealistic, 3D render, different character, different clothes, "
    "extra fingers, extra limbs, distorted face, blurry, low quality, "
    "text, watermark, logo, frame, collage"
)


def generate_image_prompts(language="en"):
    """Return one vertical 2D illustration prompt per scene."""
    scene_data = generate_scenes(language)
    character = get_character("CHAR_001")
    character_reference = create_character_prompt(character)

    prompts = []
    for scene in scene_data["scenes"]:
        prompts.append({
            "scene_number": scene["scene_number"],
            "start": scene["start"],
            "end": scene["end"],
            "language": language,
            "aspect_ratio": "9:16",
            "width": 1024,
            "height": 1792,
            "style": "cinematic hand-painted 2D horror animation, "
                     "dark atmospheric illustration",
            "prompt": (
                scene["visual_prompt"]
                + " Main character reference: "
                + character_reference
                + " Preserve the exact same face, hairstyle, age, body "
                  "proportions and dark grey hoodie in every image. "
                  "Use a coherent charcoal, dark blue, muted brown and "
                  "cold white palette. Strong composition, readable "
                  "silhouette, dramatic cinematic lighting."
            ),
            "negative_prompt": NEGATIVE_PROMPT,
            "character_id": character["id"],
            "consistency_group": "daniel_v1",
        })

    return {
        "project": "NIGHTMARE FACTORY AI",
        "title": scene_data["title"],
        "language": language,
        "image_count": len(prompts),
        "provider": "not_configured",
        "images": prompts,
    }
