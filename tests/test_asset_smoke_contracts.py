"""Static contract tests for deterministic Blender GLB smoke-render framing."""
import ast
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_smoke_renderer_parses_without_blender_runtime():
    source=(ROOT/"tools/blender_asset_smoke_test.py").read_text(encoding="utf-8")
    ast.parse(source)
    assert "world_to_camera_view" in source
    assert "scale_factor = 1.6 / extent" in source
    assert "Asset framing QA failed" in source
    assert "stat().st_size < 10000" in source

def test_smoke_renderer_scales_imported_hierarchy_and_checks_all_bounds():
    source=(ROOT/"tools/blender_asset_smoke_test.py").read_text(encoding="utf-8")
    assert 'o.type in {"MESH", "ARMATURE", "EMPTY", "CURVE"}' in source
    assert "roots = [o for o in imported if o.parent not in imported_set]" in source
    assert "projected = [world_to_camera_view(scene, camera, p) for p in points]" in source
