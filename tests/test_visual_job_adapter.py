import unittest

from clipping_factory.visual_job_adapter import build_visual_job, validate_visual_job


def sample_episode():
    return {
        "title": "The House That Listens",
        "language": "en",
        "format": "youtube_longform_16_9",
        "measured_duration_seconds": 240.0,
        "voice_master": "audio/voice_master.wav",
        "subtitles": "audio/subtitles.srt",
        "word_cues": "audio/word_cues.json",
        "word_timing_source": "faster_whisper_word_timestamps",
        "source_footage_downloaded": False,
        "scenes": [
            {
                "scene_id": "en-scene-01",
                "scene_number": 1,
                "measured_start": 0.0,
                "measured_end": 120.0,
                "narration": "A character enters a silent house.",
                "visual_prompt": "A blocky protagonist enters a dark house.",
                "character_lock": "Mara: same blocky avatar, dark hair and teal jacket in every shot.",
            },
            {
                "scene_id": "en-scene-02",
                "scene_number": 2,
                "measured_start": 120.0,
                "measured_end": 240.0,
                "narration": "A shadow moves behind the upstairs window.",
                "visual_prompt": "A blocky silhouette appears behind an upstairs window.",
                "character_lock": "Mara: same blocky avatar, dark hair and teal jacket in every shot.",
            },
        ],
    }


class VisualJobAdapterTests(unittest.TestCase):
    def test_builds_measured_sixteen_by_nine_longform_job(self):
        cues = [
            {"word": "A", "start": 0.1, "end": 0.25},
            {"word": "character", "start": 0.26, "end": 0.7},
        ]
        job = build_visual_job(sample_episode(), cues)
        self.assertEqual(16, job["shot_count"])
        self.assertEqual(240.0, job["duration_seconds"])
        self.assertEqual("youtube_longform_16_9", job["format"])
        self.assertEqual("16:9", job["render_target"]["aspect_ratio"])
        self.assertEqual(24, job["fps"])
        self.assertEqual("measured_voice", job["timing_mode"])
        self.assertEqual("audio/voice_master.wav", job["audio"]["master"])
        self.assertTrue(job["audio"]["word_cues_embedded"])
        self.assertEqual("Mara: same blocky avatar, dark hair and teal jacket in every shot.", job["shots"][0]["character_lock"])
        self.assertEqual([], validate_visual_job(job))

    def test_accepts_all_four_channel_languages(self):
        for language in ("it", "en", "de", "hi"):
            with self.subTest(language=language):
                episode = sample_episode()
                episode["language"] = language
                job = build_visual_job(episode)
                self.assertEqual(language, job["language"])
                self.assertEqual(144, job["shot_count"])
                self.assertEqual([], validate_visual_job(job))

    def test_preserves_vertical_short_format_when_requested(self):
        episode = sample_episode()
        episode["format"] = "vertical_9_16"
        job = build_visual_job(episode)
        self.assertEqual("vertical_9_16", job["format"])
        self.assertEqual("9:16", job["render_target"]["aspect_ratio"])

    def test_fills_measured_tts_silence_with_scene_holds(self):
        episode = sample_episode()
        episode["scenes"][0]["measured_end"] = 119.78
        episode["scenes"][1]["measured_start"] = 120.0
        episode["scenes"][1]["measured_end"] = 239.78
        job = build_visual_job(episode)
        first_scene = [shot for shot in job["shots"] if shot["scene_id"] == 1]
        second_scene = [shot for shot in job["shots"] if shot["scene_id"] == 2]
        self.assertEqual(120.0, first_scene[-1]["end"])
        self.assertEqual(120.0, second_scene[0]["start"])
        self.assertEqual(240.0, second_scene[-1]["end"])
        self.assertEqual([], validate_visual_job(job))

    def test_requires_measured_scene_timing(self):
        episode = sample_episode()
        del episode["scenes"][0]["measured_start"]
        with self.assertRaisesRegex(ValueError, "measured voice timing"):
            build_visual_job(episode)

    def test_rejects_scene_timeline_that_does_not_cover_audio(self):
        episode = sample_episode()
        episode["scenes"][1]["measured_end"] = 230.0
        with self.assertRaisesRegex(ValueError, "does not cover"):
            build_visual_job(episode)

    def test_rejects_word_cue_outside_episode(self):
        cues = [{"word": "late", "start": 239.8, "end": 241.0}]
        with self.assertRaisesRegex(ValueError, "word cue"):
            build_visual_job(sample_episode(), cues)


if __name__ == "__main__":
    unittest.main()
