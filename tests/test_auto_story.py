import unittest
from auto_story import daily_story

class DailyStoryTests(unittest.TestCase):
    def test_languages_and_scene_count(self):
        for day in ("2027-01-01", "2027-01-02", "2027-01-03"):
            for lang in ("it", "de", "hi"):
                story = daily_story(lang, day)
                self.assertEqual(len(story["scenes"]), 6)
                self.assertTrue(story["title"])
                self.assertEqual(story, daily_story(lang, day))

    def test_multiple_plots(self):
        titles = {daily_story("it", f"2027-01-{day:02d}")["title"]
                  for day in range(1, 32)}
        self.assertEqual(len(titles), 3)
