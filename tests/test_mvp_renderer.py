import tempfile
import unittest
from pathlib import Path

from mvp_renderer import DURATION, SCENES, draw_frame, render
from nightmare_audio import build_word_srt


class MvpRendererTests(unittest.TestCase):
    def test_first_mvp_is_a_short_italian_story(self):
        self.assertEqual(DURATION, 30)
        self.assertEqual(len(SCENES), 3)
        self.assertTrue(all(scene["narration"] for scene in SCENES))
        self.assertEqual([scene["visual"] for scene in SCENES], ["door", "phone", "closet"])

    def test_visual_frames_are_generated_without_blender(self):
        with tempfile.TemporaryDirectory() as directory:
            for scene in SCENES:
                target = Path(directory) / f"{scene['visual']}.png"
                draw_frame(scene["visual"], target)
                self.assertTrue(target.exists())
                self.assertGreater(target.stat().st_size, 1000)

    def test_story_frames_change_over_time(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.png"
            later = Path(directory) / "later.png"
            draw_frame("closet", first, frame=0)
            draw_frame("closet", later, frame=40)
            self.assertNotEqual(first.read_bytes(), later.read_bytes())

    def test_captions_reveal_one_word_at_a_time(self):
        srt = build_word_srt(
            [{"start": 0, "end": 5, "narration": "Marta sente bussare"}],
            language="it", max_words=1, max_chars=18,
        )
        caption_lines = [
            line for line in srt.splitlines()
            if line.strip() and "-->" not in line and not line.strip().isdigit()
        ]
        self.assertEqual(caption_lines, ["Marta", "sente", "bussare"])

    def test_first_mvp_rejects_other_languages_explicitly(self):
        with self.assertRaises(ValueError):
            render("en")


if __name__ == "__main__":
    unittest.main()
