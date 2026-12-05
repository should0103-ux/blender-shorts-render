import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from creator_studio.video_assembly import assemble_approved_edl
from creator_studio.master_qa import inspect_master


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe not installed")
class FFmpegAssemblyIntegrationTests(unittest.TestCase):
    def test_two_synthetic_shots_assemble_into_vertical_mp4(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            clips = [root / "shot-a.mp4", root / "shot-b.mp4"]
            for index, clip in enumerate(clips):
                color = "red" if index == 0 else "blue"
                subprocess.run([
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
                    "-f", "lavfi", "-i", f"color=c={color}:s=320x240:r=24:d=1",
                    "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(clip)
                ], check=True, capture_output=True)
            output = root / "assembled.mp4"
            edl = {"approval_status": "approved", "shots": [
                {"shot_id": "shot-a", "render_path": str(clips[0]), "source_in": 0, "source_out": 0.8},
                {"shot_id": "shot-b", "render_path": str(clips[1]), "source_in": 0.1, "source_out": 0.9},
            ]}
            result = assemble_approved_edl(edl, str(output), width=180, height=320, fps=24)
            self.assertEqual(result.status, "assembled", result.errors)
            probe = subprocess.run([
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height", "-of", "csv=s=x:p=0", str(output)
            ], check=True, capture_output=True, text=True)
            self.assertEqual(probe.stdout.strip(), "180x320")
            self.assertGreater(output.stat().st_size, 1000)
            qa = inspect_master(str(output), width=180, height=320, fps=24, require_audio=False)
            self.assertEqual(qa.status, "pass", qa.errors)


if __name__ == "__main__":
    unittest.main()
