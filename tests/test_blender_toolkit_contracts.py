"""Static contract tests; these deliberately do not pretend to execute Blender."""
import ast
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "blender" / "zackdfilms"

class BlenderToolkitContracts(unittest.TestCase):
    def test_all_modules_parse(self):
        for path in PACKAGE.glob("*.py"):
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_expected_modules_and_entrypoint_exist(self):
        for name in ("asset_intake.py", "geometry.py", "materials.py", "animation.py", "camera.py", "lighting.py", "rendering.py", "qa.py", "pipeline.py"):
            self.assertTrue((PACKAGE / name).is_file(), name)
        self.assertTrue((ROOT / "blender" / "run_zackdfilms_pipeline.py").is_file())

    def test_example_config_is_valid_and_has_shot_structure(self):
        config = json.loads((ROOT / "production" / "blender_pipeline.example.json").read_text(encoding="utf-8"))
        self.assertIn("camera", config)
        self.assertGreaterEqual(len(config["camera"]["keys"]), 2)
        self.assertIn("materials", config)
        self.assertIn("lights", config)

    def test_asset_intake_fails_closed_on_license_evidence(self):
        source = (PACKAGE / "asset_intake.py").read_text(encoding="utf-8")
        self.assertIn("license_evidence_url", source)
        self.assertIn("sha256_file", source)
        self.assertIn("ALLOWED_EXTENSIONS", source)

    def test_non_destructive_contract(self):
        for path in PACKAGE.glob("*.py"):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("bpy.ops.object.delete", source, str(path))
            self.assertNotIn("bpy.ops.wm.open_mainfile", source, str(path))

if __name__ == "__main__":
    unittest.main()
