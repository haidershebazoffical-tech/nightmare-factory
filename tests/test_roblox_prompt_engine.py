import unittest

from character_generator import create_character_prompt, get_character
from roblox_prompt_engine import build_roblox_scene_prompt, scene_direction
from scene_generator import generate_scenes


class RobloxPromptEngineTests(unittest.TestCase):
    def test_character_is_blocky_3d_and_consistent(self):
        prompt = create_character_prompt(get_character("CHAR_001")).lower()
        self.assertIn("roblox", prompt)
        self.assertIn("blocky", prompt)
        self.assertIn("identical", prompt)

    def test_scene_prompt_contains_action_camera_and_continuity(self):
        scene = {"narration": "Daniel hears a phone ringing in the dark."}
        prompt = build_roblox_scene_prompt(scene, "Daniel reference", 2).lower()
        for term in ("3d", "roblox", "camera movement", "animate", "continuity", "phone"):
            self.assertIn(term, prompt)

    def test_scene_directions_are_not_identical(self):
        first = scene_direction(1)
        second = scene_direction(2)
        self.assertNotEqual(first["camera"], second["camera"])
        self.assertNotEqual(first["animation"], second["animation"])

    def test_all_languages_receive_six_detailed_scenes(self):
        for language in ("it", "en", "de", "hi"):
            result = generate_scenes(language)
            self.assertEqual(len(result["scenes"]), 6)
            for scene in result["scenes"]:
                self.assertIn("Roblox", scene["visual_prompt"])
                self.assertIn("continuity_id", scene)
                self.assertTrue(scene["camera_motion"])
                self.assertTrue(scene["environment"])


if __name__ == "__main__":
    unittest.main()
