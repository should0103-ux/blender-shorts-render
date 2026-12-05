import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from creator_studio.video_assembly import (
    assemble_approved_edl, build_ffmpeg_command, validate_edit_decision_list,
)


class VideoAssemblyTests(unittest.TestCase):
    def test_edl_rejects_duplicate_ids_and_bad_ranges(self):
        edl = {"shots": [
            {"shot_id": "s1", "render_path": "/tmp/a.mp4", "source_in": 2, "source_out": 1},
            {"shot_id": "s1", "render_path": "/tmp/b.mp4", "source_in": 0, "source_out": 1},
        ]}
        errors = validate_edit_decision_list(edl)
        self.assertTrue(any("unique" in e for e in errors))
        self.assertTrue(any("source_out" in e for e in errors))

    def test_command_normalizes_vertical_video_and_optional_audio(self):
        command = build_ffmpeg_command(["a.mp4", "b.mp4"], "master.mp4", audio_path="mix.wav")
        joined = " ".join(command)
        self.assertIn("concat=n=2", joined)
        self.assertIn("scale=1080:1920", joined)
        self.assertIn("192k", joined)
        self.assertIn("libx264", joined)
        self.assertIn("-n", command)
        trimmed = build_ffmpeg_command(["a.mp4"], "x.mp4", clip_ranges=[(1.5, 3.0)])
        self.assertIn("trim=start=1.5:end=3.0", " ".join(trimmed))

    def test_unapproved_edl_blocks(self):
        result = assemble_approved_edl({"approval_status": "draft", "shots": []}, "out.mp4")
        self.assertEqual(result.status, "blocked")

    def test_missing_render_blocks_without_calling_ffmpeg(self):
        edl = {"approval_status": "approved", "shots": [
            {"shot_id": "s1", "render_path": "/missing/shot.mp4", "source_in": 0, "source_out": 1}
        ]}
        runner = lambda *a, **k: self.fail("FFmpeg must not run for missing clips")
        result = assemble_approved_edl(edl, "out.mp4", runner=runner, ffmpeg_path="ffmpeg")
        self.assertEqual(result.status, "blocked")

    def test_existing_master_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            clip = Path(folder) / "clip.mp4"
            clip.write_bytes(b"clip")
            output = Path(folder) / "master.mp4"
            output.write_bytes(b"existing")
            edl = {"approval_status": "approved", "shots": [
                {"shot_id": "s1", "render_path": str(clip), "source_in": 0, "source_out": 1}
            ]}
            result = assemble_approved_edl(edl, str(output), ffmpeg_path="ffmpeg")
            self.assertEqual(result.status, "blocked")
            self.assertEqual(output.read_bytes(), b"existing")


if __name__ == "__main__":
    unittest.main()
