import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from creator_studio.audio_mix import mix_audio_plan


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe not installed")
class FFmpegAudioIntegrationTests(unittest.TestCase):
    def test_voice_and_music_stems_mix_into_nonempty_audio(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            voice, music = root / "voice.wav", root / "music.wav"
            for path, freq in ((voice, 440), (music, 220)):
                subprocess.run([
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
                    "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=1:sample_rate=48000",
                    "-c:a", "pcm_s16le", str(path)
                ], check=True, capture_output=True)
            output = root / "mix.m4a"
            plan = {"approval_status": "approved", "stems": [
                {"stem_id": "voice", "role": "voice", "path": str(voice), "gain_db": 0, "delay_ms": 0},
                {"stem_id": "music", "role": "music", "path": str(music), "gain_db": -18, "delay_ms": 0},
            ]}
            result = mix_audio_plan(plan, str(output))
            self.assertEqual(result.status, "mixed", result.errors)
            probe = subprocess.run([
                "ffprobe", "-v", "error", "-select_streams", "a:0",
                "-show_entries", "stream=codec_name,sample_rate", "-of", "default=nw=1", str(output)
            ], check=True, capture_output=True, text=True)
            self.assertIn("codec_name=aac", probe.stdout)
            self.assertIn("sample_rate=48000", probe.stdout)
            self.assertGreater(output.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
