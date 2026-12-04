"""Blender background import and low-resolution render smoke test for GLB files."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

def args_after_separator():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset-dir", required=True)
    parser.add_argument("--report", required=True)
    return parser.parse_args(values)

def reset_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.actions):
        pass

def render_smoke(mesh_objects, output_path):
    scene = bpy.context.scene
    points = [obj.matrix_world @ Vector(corner) for obj in mesh_objects for corner in obj.bound_box]
    if not points:
        raise RuntimeError("Imported scene has no mesh bounds")
    mins = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    maxs = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    center = (mins + maxs) / 2
    radius = max((maxs - mins).length / 2, 0.5)
    camera_data = bpy.data.cameras.new("AssetSmokeCamera")
    camera = bpy.data.objects.new("AssetSmokeCamera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = center + Vector((2.8, -4.2, 2.4)) * radius
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = 50
    scene.camera = camera
    light_data = bpy.data.lights.new("AssetSmokeKey", type="AREA")
    light = bpy.data.objects.new("AssetSmokeKey", light_data)
    scene.collection.objects.link(light)
    light.location = center + Vector((1.5, -2.0, 3.0)) * radius
    light_data.energy = 1200
    light_data.shape = "DISK"
    light_data.size = max(radius * 3, 1)
    light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 320
    scene.render.resolution_y = 320
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output_path)
    scene.render.film_transparent = False
    bpy.ops.render.render(write_still=True)
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Smoke render output was not created")

def main():
    args = args_after_separator()
    asset_dir = Path(args.asset_dir).resolve()
    report_path = Path(args.report).resolve()
    results = []
    for asset_path in sorted(asset_dir.glob("*.glb")):
        reset_scene()
        before_actions = set(a.name for a in bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(asset_path))
        meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        armatures = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
        actions = [a.name for a in bpy.data.actions if a.name not in before_actions]
        if not meshes:
            raise RuntimeError(f"{asset_path.name}: no mesh objects imported")
        render_path = report_path.parent / (asset_path.stem + "_smoke.png")
        render_smoke(meshes, render_path)
        results.append({
            "file": asset_path.name, "status": "passed",
            "mesh_objects": len(meshes), "armatures": len(armatures),
            "animation_actions": actions, "smoke_render": render_path.name
        })
        print(f"ASSET_IMPORT_PASS {asset_path.name}: meshes={len(meshes)} armatures={len(armatures)} actions={len(actions)}")
    if not results:
        raise RuntimeError("No GLB assets found for Blender import validation")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"blender_version": bpy.app.version_string, "results": results}, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
