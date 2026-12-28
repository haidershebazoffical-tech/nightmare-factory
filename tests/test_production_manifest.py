import tempfile
import unittest
from pathlib import Path

from PIL import Image

from production_manifest import build_shot_manifest
from quality_gate import validate_frame_sequence, validate_manifest


def sample_story(duration=20):
    scenes = []
    for index in range(2):
        start = index * (duration / 2)
        end = (index + 1) * (duration / 2)
        scenes.append({
            "scene": index + 1,
            "start": start,
            "end": end,
            "narration": f"Original narration for scene {index + 1}.",
            "visual_prompt": f"A cinematic horror scene, beat {index + 1}.",
        })
    return {"title": "Test", "language": "en", "scenes": scenes}


class ProductionManifestTests(unittest.TestCase):
    def test_splits_story_into_contiguous_shots(self):
        manifest = build_shot_manifest(sample_story(20), shot_seconds=5)
        self.assertEqual(manifest["shot_count"], 4)
        self.assertEqual(manifest["shots"][0]["start"], 0)
        self.assertEqual(manifest["shots"][-1]["end"], 20)
        self.assertEqual(validate_manifest(manifest), [])

    def test_rejects_timeline_gap(self):
        story = sample_story(20)
        story["scenes"][1]["start"] = 12
        with self.assertRaises(ValueError):
            build_shot_manifest(story)

    def test_rejects_missing_visual_prompt(self):
        story = sample_story(20)
        story["scenes"][0]["visual_prompt"] = ""
        with self.assertRaises(ValueError):
            build_shot_manifest(story)

    def test_quality_gate_rejects_one_minute_story_for_longform(self):
        manifest = build_shot_manifest(sample_story(60), shot_seconds=5)
        errors = validate_manifest(manifest, min_duration=240)
        self.assertTrue(any("below required" in error for error in errors))

    def test_quality_gate_accepts_four_minute_manifest(self):
        manifest = build_shot_manifest(sample_story(240), shot_seconds=5)
        self.assertEqual(manifest["shot_count"], 48)
        self.assertEqual(validate_manifest(manifest, min_duration=240), [])

    def test_frame_gate_detects_static_sequence(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / "a.png", Path(folder) / "b.png"]
            for path in paths:
                Image.new("RGB", (540, 960), "black").save(path)
            errors = validate_frame_sequence(paths)
            self.assertTrue(any("identical" in error for error in errors))

    def test_frame_gate_accepts_changing_frames(self):
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder) / "a.png", Path(folder) / "b.png"
            Image.new("RGB", (540, 960), "black").save(first)
            Image.new("RGB", (540, 960), "white").save(second)
            self.assertEqual(validate_frame_sequence([first, second]), [])


if __name__ == "__main__":
    unittest.main()
