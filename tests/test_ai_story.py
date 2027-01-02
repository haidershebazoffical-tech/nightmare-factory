import unittest
from ai_story import validate, fallback

class AIStoryTests(unittest.TestCase):
    def test_fallback_has_all_languages(self):
        data = fallback("2027-01-02")
        self.assertEqual(set(data), {"en", "it", "de", "hi"})
        self.assertIs(validate(data), data)

    def test_rejects_incomplete_story(self):
        with self.assertRaises(ValueError):
            validate({"it": {"title": "test", "scenes": []}})

    def test_rejects_empty_narration(self):
        data = fallback("2027-01-02")
        data["en"]["scenes"][0]["narration"] = ""
        with self.assertRaises(ValueError):
            validate(data)
