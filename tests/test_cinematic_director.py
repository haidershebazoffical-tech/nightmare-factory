import unittest

from cinematic_director import build_cinematic_manifest, validate_cinematic_manifest


def sample_story():
    return {
        "title": "The Caller",
        "language": "en",
        "scenes": [
            {"scene": 1, "narration": "At three in the morning Daniel heard a phone ring.", "visual_prompt": "Daniel in a dark bedroom."},
            {"scene": 2, "narration": "The caller ID showed his own name.", "visual_prompt": "A phone glows on a nightstand."},
            {"scene": 3, "narration": "A voice whispered do not turn around.", "visual_prompt": "Daniel looks toward the doorway."},
        ],
    }


class CinematicDirectorTests(unittest.TestCase):
    def test_creates_eight_distinct_cuts_per_scene(self):
        manifest = build_cinematic_manifest(sample_story())
        self.assertEqual(24, manifest["shot_count"])
        self.assertEqual(24, len(manifest["shots"]))
        self.assertGreaterEqual(len({s["camera"] for s in manifest["shots"]}), 4)
        self.assertGreaterEqual(len({s["camera_motion"] for s in manifest["shots"]}), 4)
        self.assertEqual(3, sum(bool(s["narration"]) for s in manifest["shots"]))

    def test_preserves_authored_scene_direction(self):
        story = sample_story()
        story["scenes"][0].update({
            "character_action": "Daniel raises the receiver and recoils as his own voice answers.",
            "camera": "low_medium",
            "camera_motion": "slow_crane",
            "emotion": "dread",
            "environment_action": "The bedroom door opens one inch without a hand touching it.",
            "lighting": "cold blue phone glow",
            "sound_cues": ["phone ring", "breathing through receiver"],
            "continuity_id": "bedroom-night-01",
        })
        manifest = build_cinematic_manifest(story)
        first_scene_shots = [shot for shot in manifest["shots"] if shot["scene_id"] == 1]
        self.assertTrue(all(shot["character_action"].startswith("Daniel raises the receiver") for shot in first_scene_shots))
        self.assertEqual("low_medium", first_scene_shots[0]["camera"])
        self.assertEqual("slow_crane", first_scene_shots[0]["camera_motion"])
        self.assertEqual("dread", first_scene_shots[0]["emotion"])
        self.assertEqual("cold blue phone glow", first_scene_shots[0]["lighting"])
        self.assertEqual("bedroom-night-01", first_scene_shots[0]["continuity_id"])
        self.assertEqual("phone ring", first_scene_shots[0]["sound_cue"])
        self.assertEqual("breathing through receiver", first_scene_shots[1]["sound_cue"])

    def test_measured_voice_timing_is_authoritative(self):
        timings = {"1": {"start": 0.0, "end": 4.0}, "2": {"start": 4.0, "end": 7.0}, "3": {"start": 7.0, "end": 11.0}}
        manifest = build_cinematic_manifest(sample_story(), voice_timings=timings)
        self.assertEqual("measured_voice", manifest["shots"][0]["timing_source"])
        self.assertEqual(11.0, manifest["duration_seconds"])
        self.assertEqual(0.5, manifest["shots"][0]["duration_seconds"])

    def test_timeline_and_direction_quality_gate(self):
        manifest = build_cinematic_manifest(sample_story())
        self.assertEqual([], validate_cinematic_manifest(manifest))
        manifest["shots"][2]["continuity_id"] = ""
        self.assertTrue(any("continuity lock" in e for e in validate_cinematic_manifest(manifest)))

    def test_four_languages_supported(self):
        for language in ("it", "en", "de", "hi"):
            story = sample_story()
            story["language"] = language
            manifest = build_cinematic_manifest(story)
            self.assertEqual(24, manifest["shot_count"])


if __name__ == "__main__":
    unittest.main()
