import tempfile
import unittest
import wave
from pathlib import Path

from nightmare_audio import build_word_srt, create_sfx_track


class NightmareAudioIntegrationTests(unittest.TestCase):
    def test_purffle_effect_track_is_real_audio(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            destination = create_sfx_track(
                Path(temp_dir) / "effects.wav",
                duration=30,
                scene_starts=[10, 20],
                extra_events=[(28.5, "hit")],
            )
            self.assertIsNotNone(destination)
            with wave.open(str(destination), "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getframerate(), 48000)
                self.assertEqual(audio.getnframes(), 30 * 48000)
                self.assertGreater(destination.stat().st_size, 2_800_000)

    def test_word_timed_captions_use_short_chunks_and_scene_offsets(self):
        scenes = [
            {
                "start": 0,
                "end": 5,
                "narration": "Alle tre di notte Marta sentì bussare alla porta.",
            },
            {
                "start": 5,
                "end": 10,
                "narration": "Poi il telefono vibrò. Non aprire. Sono già dentro.",
            },
        ]
        result = build_word_srt(scenes, language="it")
        self.assertIn("00:00:05", result)
        self.assertIn("Alle tre", result)
        self.assertIn("Non aprire.", result)
        self.assertGreater(result.count("-->"), 3)


if __name__ == "__main__":
    unittest.main()
