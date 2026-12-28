"""Structured cinematic prompt builder for consistent Roblox-like 3D horror scenes.

Prompts describe renderable geometry, actions, camera framing, lighting and continuity.
They are provider-neutral and intentionally avoid requesting impossible cinematic effects.
"""

SHOT_DESIGNS = {
    1: {
        "framing": "vertical wide establishing shot, room layout clearly readable",
        "camera": "slow low-height dolly from doorway toward the bed",
        "action": "Daniel sits on the edge of the bed, shoulders slightly hunched, looking toward the stopped clock",
        "environment": "small modern apartment bedroom, wooden bedside table, unmade dark-blue bed, narrow hallway visible through an open door, digital clock reading 03:00",
        "lighting": "cold moonlight through blinds with a weak warm bedside practical light",
        "mood": "quiet isolation and unease",
    },
    2: {
        "framing": "medium close-up, phone and Daniel's blocky hand both visible",
        "camera": "controlled push-in toward the vibrating phone, then a slight rack focus to Daniel",
        "action": "the phone visibly vibrates against the wooden nightstand; Daniel turns his head toward it and reaches slowly",
        "environment": "same bedroom and same nightstand, phone screen glowing on the wood, clock still reading 03:00",
        "lighting": "phone glow adds a small cool highlight to Daniel's sleeve and the tabletop",
        "mood": "an ordinary object behaving unnaturally",
    },
    3: {
        "framing": "tight over-the-shoulder insert of the phone screen, Daniel's shoulder in foreground",
        "camera": "slow macro-style push toward the screen, keep the phone legible and centered",
        "action": "the incoming caller display shows Daniel's own contact name; his thumb hesitates above the answer control",
        "environment": "same nightstand, same phone, same bedroom; do not change props or character design",
        "lighting": "screen is the key light, background falls into deep blue-black shadow",
        "mood": "confusion turning into dread",
    },
    4: {
        "framing": "medium side profile of Daniel, with the dark doorway visible behind him",
        "camera": "slow lateral arc from Daniel's front toward his shoulder, never lose spatial continuity",
        "action": "Daniel raises the phone to his ear and freezes; a tall indistinct silhouette becomes visible in the doorway behind him",
        "environment": "same bedroom connected to the same narrow hallway; silhouette remains several steps behind Daniel",
        "lighting": "thin cold rim light outlines the silhouette; Daniel's face is lit by the phone",
        "mood": "the first unmistakable sign of a presence",
    },
    5: {
        "framing": "tight reaction close-up on Daniel's square face, shadow softly visible over his shoulder",
        "camera": "very slow creeping push-in with restrained handheld tension",
        "action": "Daniel's eyes widen, eyebrows lift, jaw tightens; he does not turn around; the unseen presence leans closer",
        "environment": "same room, doorway and furniture remain in their established positions",
        "lighting": "flickering cold overhead light briefly reveals the silhouette's height",
        "mood": "immediate fear and helpless anticipation",
    },
    6: {
        "framing": "low-angle medium-wide reveal, Daniel foreground and silhouette behind him in one readable composition",
        "camera": "slow pull-back to reveal the distance between Daniel and the figure, then hold",
        "action": "the phone displays the final warning; a long dark blocky hand slowly settles on Daniel's shoulder; Daniel remains rigid",
        "environment": "same bedroom, same nightstand, same doorway, same phone and clock; preserve exact screen-side and character positions",
        "lighting": "brief phone-screen flash, deep shadows, crisp silhouette separation, no gore",
        "mood": "final supernatural reveal and abrupt dread",
    },
}

CHARACTER_LOCK = (
    "CHARACTER LOCK: Daniel is the same stylized blocky Roblox-like young adult male in every shot; "
    "short messy black block-shaped hair, medium warm skin tone, dark square expressive eyes, "
    "dark charcoal hoodie, black straight-leg trousers, dark sneakers, average blocky proportions. "
    "Keep identical head shape, hair, outfit colors, body scale and facial design. "
    "Do not add accessories or change clothing."
)

STYLE_LOCK = (
    "VISUAL STYLE: polished real-time 3D Roblox-inspired machinima, unmistakably blocky avatar anatomy "
    "with rectangular torso and limbs, cuboid hands and feet, simple expressive face, clean low-poly geometry, "
    "detailed 3D environment, cinematic volumetric lighting, physically coherent shadows, rich depth, "
    "subtle material roughness, high-quality game-cinematic rendering. This is animated 3D footage, "
    "not a 2D illustration, not a slideshow, not a still poster."
)

NEGATIVE_RULES = (
    "AVOID: photorealistic humans, 2D drawings, anime, flat vector art, static poster composition, "
    "slideshows, duplicated characters, extra limbs, melted geometry, changing clothes, changing hairstyle, "
    "random props, floating objects, unreadable fake text, watermarks, logos, gore, sudden location changes, "
    "unmotivated camera cuts, extreme camera shake."
)


def build_roblox_scene_prompt(scene, character_prompt, scene_index):
    """Build one detailed and continuity-safe prompt for a story scene."""
    design = SHOT_DESIGNS.get(scene_index, SHOT_DESIGNS[1])
    narration = " ".join(str(scene.get("narration", "")).split())
    if not narration:
        raise ValueError("scene narration is required")
    if not character_prompt:
        raise ValueError("character prompt is required")

    return (
        f"{STYLE_LOCK} "
        f"{CHARACTER_LOCK} "
        f"SCENE STORY BEAT: {narration} "
        f"ENVIRONMENT AND PROPS: {design['environment']}. "
        f"CHARACTER ACTION: {design['action']}. "
        f"SHOT COMPOSITION: {design['framing']}. "
        f"CAMERA MOVEMENT: {design['camera']}. "
        f"LIGHTING: {design['lighting']}. "
        f"EMOTIONAL TONE: {design['mood']}. "
        "CONTINUITY: one continuous location and timeline; preserve all established room geometry, "
        "prop positions, character identity, screen direction and lighting logic from the previous shot. "
        "Animate the described action visibly throughout the shot; do not hold a static pose. "
        "Use natural restrained body motion, purposeful head and eye direction, clear readable gestures, "
        "and smooth camera motion. "
        f"CHARACTER REFERENCE: {character_prompt} "
        f"{NEGATIVE_RULES}"
    )


def scene_direction(scene_index):
    """Expose concise render metadata for engines that accept separate camera/action fields."""
    design = SHOT_DESIGNS.get(scene_index, SHOT_DESIGNS[1])
    return {
        "camera": design["framing"],
        "camera_motion": design["camera"],
        "animation": design["action"],
        "environment": design["environment"],
        "lighting": design["lighting"],
        "mood": design["mood"],
    }
