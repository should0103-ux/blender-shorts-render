import tempfile
import unittest
from pathlib import Path

from creator_studio.audio_mix import build_audio_mix_command, mix_audio_plan, validate_audio_plan


class AudioMixTests(unittest.TestCase):
    def test_plan_rejects_invalid_gain_and_duplicate_ids(self):
        plan = {"stems": [
            {"stem_id": "v", "role": "voice", "path": "/a.wav", "gain_db": 20, "delay_ms": 0},
            {"stem_id": "v", "role": "music", "path": "/b.wav", "gain_db": 0, "delay_ms": 0},
        ]}
        errors = validate_audio_plan(plan)
        self.assertTrue(any("gain_db" in e for e in errors))
        self.assertTrue(any("unique" in e for e in errors))

    def test_command_mixes_delayed_stems_with_limiter(self):
        command = build_audio_mix_command([
            {"path": "voice.wav", "gain_db": 0, "delay_ms": 0},
            {"path": "music.wav", "gain_db": -18, "delay_ms": 1200},
        ], "mix.m4a")
        joined = " ".join(command)
        self.assertIn("amix=inputs=2", joined)
        self.assertIn("volume=-18.0dB", joined)
        self.assertIn("adelay=1200|1200", joined)
        self.assertIn("alimiter=limit=0.95", joined)
        self.assertIn("-n", command)

    def test_unapproved_audio_plan_blocks(self):
        result = mix_audio_plan({"approval_status": "draft", "stems": []}, "mix.m4a")
        self.assertEqual(result.status, "blocked")

    def test_missing_stems_block_before_ffmpeg(self):
        plan = {"approval_status": "approved", "stems": [
            {"stem_id": "v", "role": "voice", "path": "/missing/voice.wav", "gain_db": 0, "delay_ms": 0}
        ]}
        runner = lambda *a, **k: self.fail("FFmpeg must not run for missing stems")
        result = mix_audio_plan(plan, "mix.m4a", runner=runner, ffmpeg_path="ffmpeg")
        self.assertEqual(result.status, "blocked")

    def test_existing_mix_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mix.m4a"
            path.write_bytes(b"keep")
            result = mix_audio_plan({"approval_status": "approved", "stems": [
                {"stem_id": "v", "role": "voice", "path": str(path), "gain_db": 0, "delay_ms": 0}
            ]}, str(path), ffmpeg_path="ffmpeg")
            self.assertEqual(result.status, "blocked")
            self.assertEqual(path.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
