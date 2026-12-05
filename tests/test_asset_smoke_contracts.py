"""Static contract tests for deterministic Blender GLB smoke-render framing."""
import ast
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class AssetSmokeContracts(unittest.TestCase):
    def test_smoke_renderer_parses_without_blender_runtime(self):
        source=(ROOT/"tools/blender_asset_smoke_test.py").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn("world_to_camera_view",source)
        self.assertIn('camera_data.type = "ORTHO"',source)
        self.assertIn("camera_data.ortho_scale = max(extent * 1.5, 1e-4)",source)
        self.assertIn("Asset framing QA failed",source)
        self.assertIn("stat().st_size < 10000",source)
        self.assertIn('"pixel_rgb_coverage":round(rgb_coverage,4)',source)
        self.assertIn("pixels = list(rendered.pixels)",source)
        self.assertIn("rgb_coverage < .02",source)
        self.assertIn("world_bg.inputs[\"Strength\"].default_value=0.0",source)
        self.assertIn("obj.hide_render=False",source)
        self.assertIn('scene.render.engine = "BLENDER_WORKBENCH"',source)
        self.assertIn("obj.visible_get(view_layer=bpy.context.view_layer)",source)
        self.assertIn('"mesh_details": mesh_details',source)
        self.assertIn('"render_mode": "Workbench solid geometry-only"',source)
        self.assertIn('"projected_frame_occupancy": frame_occupancy["projected_frame_occupancy"]',source)
        self.assertIn("if .52 <= span <= .68:",source)
        self.assertIn("span > .75",source)

    def test_smoke_renderer_scales_imported_hierarchy_and_checks_all_bounds(self):
        source=(ROOT/"tools/blender_asset_smoke_test.py").read_text(encoding="utf-8")
        self.assertIn("camera_data.clip_start = .001",source)
        self.assertIn("projected = [world_to_camera_view(scene, camera, p) for p in points]",source)

if __name__=="__main__":
    unittest.main()
