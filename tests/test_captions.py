import tempfile
import unittest
from pathlib import Path

from creator_studio.captions import render_srt, validate_caption_cues, write_srt


class CaptionTests(unittest.TestCase):
    def test_srt_timecodes_are_formatted(self):
        text = render_srt([{"start_seconds": 1.25, "end_seconds": 2.5, "text": "A short caption"}])
        self.assertIn("00:00:01,250 --> 00:00:02,500", text)

    def test_overlaps_and_long_cues_are_rejected(self):
        errors = validate_caption_cues([
            {"start_seconds": 0, "end_seconds": 2, "text": "First"},
            {"start_seconds": 1, "end_seconds": 3, "text": "x" * 90},
        ])
        self.assertTrue(any("overlaps" in e for e in errors))
        self.assertTrue(any("84 characters" in e for e in errors))

    def test_empty_text_is_rejected(self):
        self.assertTrue(any("empty text" in e for e in validate_caption_cues([
            {"start_seconds": 0, "end_seconds": 1, "text": " "}
        ])))

    def test_write_is_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "captions.srt"
            first = write_srt([{"start_seconds": 0, "end_seconds": 1, "text": "Hello"}], str(path))
            second = write_srt([{"start_seconds": 0, "end_seconds": 1, "text": "Changed"}], str(path))
            self.assertEqual(first.status, "written")
            self.assertEqual(second.status, "blocked")
            self.assertIn("Hello", path.read_text())


if __name__ == "__main__":
    unittest.main()
