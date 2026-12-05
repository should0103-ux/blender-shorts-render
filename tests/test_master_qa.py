import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from creator_studio.master_qa import inspect_master, validate_probe_data


class MasterQATests(unittest.TestCase):
    def probe(self):
        return {"streams": [
            {"codec_type": "video", "codec_name": "h264", "width": 1080, "height": 1920, "avg_frame_rate": "30/1"},
            {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000"},
        ], "format": {"duration": "30.0"}}

    def test_valid_vertical_master_passes(self):
        self.assertEqual(validate_probe_data(self.probe(), min_duration=20, max_duration=40), [])

    def test_wrong_dimensions_fps_and_missing_audio_fail(self):
        data = self.probe()
        data["streams"] = [dict(data["streams"][0], width=1920, height=1080, avg_frame_rate="24/1")]
        errors = validate_probe_data(data)
        self.assertTrue(any("dimensions" in e for e in errors))
        self.assertTrue(any("FPS" in e for e in errors))
        self.assertTrue(any("audio" in e for e in errors))

    def test_inspect_master_reads_ffprobe_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "master.mp4"
            path.write_bytes(b"fake")
            runner = lambda *a, **k: SimpleNamespace(returncode=0, stdout=json.dumps(self.probe()), stderr="")
            result = inspect_master(str(path), runner=runner, ffprobe_path="ffprobe")
            self.assertEqual(result.status, "pass")

    def test_missing_master_blocks(self):
        result = inspect_master("/missing/master.mp4")
        self.assertEqual(result.status, "blocked")


if __name__ == "__main__":
    unittest.main()
