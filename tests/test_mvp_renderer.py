import tempfile
import unittest
from pathlib import Path

from mvp_renderer import DURATION, SCENES, draw_frame, render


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

    def test_first_mvp_rejects_other_languages_explicitly(self):
        with self.assertRaises(ValueError):
            render("en")


if __name__ == "__main__":
    unittest.main()
