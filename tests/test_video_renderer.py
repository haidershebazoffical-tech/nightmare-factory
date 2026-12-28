import struct
import tempfile
import unittest
import wave
from pathlib import Path

from video_renderer import (
    VOICE_MAP,
    VOICE_LOCALES,
    build_srt,
    create_soundscape,
    subtitle_timestamp,
)


class VideoRendererTests(unittest.TestCase):
    def test_voice_map(self):
        self.assertEqual(set(VOICE_MAP), {"en", "it", "de", "hi"})
        for language, voice in VOICE_MAP.items():
            self.assertTrue(voice.startswith(VOICE_LOCALES[language] + "-"))

    def test_timestamp(self):
        self.assertEqual(subtitle_timestamp(0), "00:00:00,000")
        self.assertEqual(subtitle_timestamp(61.25), "00:01:01,250")

    def test_srt(self):
        scenes = [
            {"start": 0, "end": 10, "narration": "First scene"},
            {"start": 10, "end": 20, "narration": "Second scene"},
        ]
        result = build_srt(scenes)
        self.assertIn("00:00:00,000 --> 00:00:10,000", result)
        self.assertIn("Second scene", result)

    def test_soundscape_is_continuous_pcm_audio(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            destination = create_soundscape(Path(temp_dir) / "soundscape.wav", duration=2)
            with wave.open(str(destination), "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getframerate(), 22050)
                self.assertEqual(audio.getnframes(), 2 * 22050)
                self.assertGreater(destination.stat().st_size, 80000)
                audio.rewind()
                samples = struct.unpack("<" + "h" * audio.getnframes(), audio.readframes(audio.getnframes()))
                self.assertGreater(max(abs(sample) for sample in samples), 500)


if __name__ == "__main__":
    unittest.main()
