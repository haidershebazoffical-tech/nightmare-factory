"""Automated checks for the Nightmare Factory generation pipeline."""

import unittest

from character_generator import create_character_prompt, get_character
from image_prompt_generator import generate_image_prompts
from scene_generator import generate_scenes
from story_engine import LANGUAGES, generate_story


class StoryEngineTests(unittest.TestCase):
    def test_all_supported_languages_generate_six_timed_scenes(self):
        self.assertEqual(set(LANGUAGES), {"en", "hi", "it", "de"})
        for language in LANGUAGES:
            with self.subTest(language=language):
                story = generate_story(language)
                self.assertEqual(story["language"], language)
                self.assertEqual(len(story["scenes"]), 6)
                self.assertEqual(story["duration_seconds"], 60)
                self.assertEqual(story["scenes"][0]["start"], 0)
                self.assertEqual(story["scenes"][-1]["end"], 60)
                for scene in story["scenes"]:
                    self.assertEqual(scene["end"] - scene["start"], 10)
                    self.assertTrue(scene["narration"])
                    self.assertTrue(scene["visual_prompt"])
                    self.assertGreaterEqual(len(scene["narration"].split()), 18)

    def test_unsupported_language_raises_value_error(self):
        with self.assertRaises(ValueError):
            generate_story("fr")


class CharacterAndSceneTests(unittest.TestCase):
    def test_character_lookup_and_prompt(self):
        character = get_character("CHAR_001")
        prompt = create_character_prompt(character)
        self.assertEqual(character["name"], "Daniel")
        self.assertIn("Daniel", prompt)
        self.assertIn("hoodie", prompt)

    def test_scene_pipeline_for_every_language(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                result = generate_scenes(language)
                self.assertEqual(result["language"], language)
                self.assertEqual(result["character"], "Daniel")
                self.assertEqual(len(result["scenes"]), 6)
                for scene in result["scenes"]:
                    self.assertTrue(scene["narration"])
                    self.assertTrue(scene["visual_prompt"])
                    self.assertTrue(scene["character_description"])

    def test_image_prompts_are_consistent_and_vertical(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                result = generate_image_prompts(language)
                self.assertEqual(result["language"], language)
                self.assertEqual(result["image_count"], 6)
                self.assertEqual(len(result["images"]), 6)
                for image in result["images"]:
                    self.assertEqual(image["aspect_ratio"], "9:16")
                    self.assertEqual(image["character_id"], "CHAR_001")
                    self.assertEqual(image["consistency_group"], "daniel_v1")
                    self.assertIn("Daniel", image["prompt"])
                    self.assertTrue(image["negative_prompt"])


if __name__ == "__main__":
    unittest.main()
