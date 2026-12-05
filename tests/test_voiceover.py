import tempfile
import unittest
from pathlib import Path

from creator_studio.voiceover import build_voiceover_command, normalize_voiceover


class VoiceoverTests(unittest.TestCase):
    def test_command_uses_loudness_normalization_and_aac(self):
        command = build_voiceover_command("raw.wav", "voice.m4a")
        joined = " ".join(command)
        self.assertIn("loudnorm=I=-16.0:TP=-1.5:LRA=11", joined)
        self.assertIn("aac", joined)
        self.assertIn("-n", command)

    def test_unsafe_loudness_target_is_rejected(self):
        with self.assertRaises(ValueError):
            build_voiceover_command("raw.wav", "voice.m4a", target_lufs=-40)

    def test_missing_input_blocks_before_ffmpeg(self):
        runner = lambda *a, **k: self.fail("FFmpeg must not run for missing recording")
        result = normalize_voiceover("/missing/raw.wav", "voice.m4a", runner=runner, ffmpeg_path="ffmpeg")
        self.assertEqual(result.status, "blocked")

    def test_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "raw.wav"
            out = Path(folder) / "voice.m4a"
            src.write_bytes(b"input")
            out.write_bytes(b"keep")
            result = normalize_voiceover(str(src), str(out), ffmpeg_path="ffmpeg")
            self.assertEqual(result.status, "blocked")
            self.assertEqual(out.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
