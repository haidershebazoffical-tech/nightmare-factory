import unittest

from longform_story_engine import LANGUAGES, generate_story
from production_manifest import build_shot_manifest
from quality_gate import validate_manifest


class LongformStoryEngineTests(unittest.TestCase):
    def test_all_languages_have_24_continuous_scenes(self):
        for language in ("it", "en", "de", "hi"):
            with self.subTest(language=language):
                story = generate_story(language)
                self.assertEqual(story["language"], language)
                self.assertEqual(story["duration_seconds"], 240)
                self.assertEqual(len(story["scenes"]), 24)
                self.assertEqual(story["scenes"][0]["start"], 0)
                self.assertEqual(story["scenes"][-1]["end"], 240)
                self.assertTrue(all(s["narration"].strip() for s in story["scenes"]))
                self.assertTrue(all(s["visual_prompt"].strip() for s in story["scenes"]))

    def test_longform_manifest_passes_quality_gate(self):
        for language in ("it", "en", "de", "hi"):
            with self.subTest(language=language):
                manifest = build_shot_manifest(generate_story(language), shot_seconds=5)
                self.assertEqual(manifest["duration_seconds"], 240)
                self.assertEqual(manifest["shot_count"], 48)
                self.assertTrue(validate_manifest(manifest, min_duration=240))

    def test_unsupported_language_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_story("fr")


if __name__ == "__main__":
    unittest.main()
