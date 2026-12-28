import unittest
from video_renderer import VOICE_MAP, build_srt, subtitle_timestamp

class VideoRendererTests(unittest.TestCase):
    def test_voice_map(self):
        self.assertEqual(set(VOICE_MAP), {"en","it","de","hi"})
    def test_timestamp(self):
        self.assertEqual(subtitle_timestamp(0), "00:00:00,000")
        self.assertEqual(subtitle_timestamp(61.25), "00:01:01,250")
    def test_srt(self):
        scenes=[{"start":0,"end":10,"narration":"First scene"},{"start":10,"end":20,"narration":"Second scene"}]
        result=build_srt(scenes)
        self.assertIn("00:00:00,000 --> 00:00:10,000",result)
        self.assertIn("Second scene",result)

if __name__ == "__main__": unittest.main()
