"""Blender background import and low-resolution render smoke test for GLB files."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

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
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)

def render_smoke(mesh_objects, output_path):
    scene = bpy.context.scene
    points = [obj.matrix_world @ Vector(corner) for obj in mesh_objects for corner in obj.bound_box]
    if not points:
        raise RuntimeError("Imported scene has no mesh bounds")
    mins = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    maxs = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    center = (mins + maxs) / 2
    extent = max(maxs.x-mins.x, maxs.y-mins.y, maxs.z-mins.z)
    if not math.isfinite(extent) or extent <= 1e-8:
        raise RuntimeError("Imported mesh has invalid or zero-size bounds")

    # Normalize the imported GLB's unit scale for a consistent visual smoke render.
    # Keep the imported hierarchy intact by scaling only its top-level roots.
    imported = [o for o in scene.objects if o.type in {"MESH", "ARMATURE", "EMPTY", "CURVE"}]
    imported_set = set(imported)
    roots = [o for o in imported if o.parent not in imported_set]
    root = bpy.data.objects.new("AssetSmoke_NormalizationRoot", None)
    scene.collection.objects.link(root)
    root.location = center
    for obj in roots:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world
    scale_factor = 1.6 / extent
    root.scale = (scale_factor, scale_factor, scale_factor)
    bpy.context.view_layer.update()

    points = [obj.matrix_world @ Vector(corner) for obj in mesh_objects for corner in obj.bound_box]
    mins = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    maxs = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    center = (mins + maxs) / 2
    radius = max((maxs - mins).length / 2, 0.5)

    camera_data = bpy.data.cameras.new("AssetSmokeCamera")
    camera = bpy.data.objects.new("AssetSmokeCamera", camera_data)
    scene.collection.objects.link(camera)
    direction = Vector((2.5, -3.5, 1.8)).normalized()
    camera.location = center + direction * max(radius * 3.1, 3.0)
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera_data.lens = 50
    scene.camera = camera

    # Ensure the complete asset is inside frame and occupies a useful portion of it.
    for _ in range(20):
        bpy.context.view_layer.update()
        projected = [world_to_camera_view(scene, camera, p) for p in points]
        if any(p.z <= 0 for p in projected):
            camera.location = center + direction * (camera.location-center).length * 1.15
            camera.rotation_euler = (center-camera.location).to_track_quat("-Z","Y").to_euler()
            continue
        span = max(max(p.x for p in projected)-min(p.x for p in projected),
                   max(p.y for p in projected)-min(p.y for p in projected))
        if .52 <= span <= .68:
            break
        factor = 1.15 if span > .68 else .82
        camera.location = center + direction * (camera.location-center).length * factor
        camera.rotation_euler = (center-camera.location).to_track_quat("-Z","Y").to_euler()
    else:
        raise RuntimeError("Asset smoke camera could not achieve useful framing")
    bpy.context.view_layer.update()
    projected = [world_to_camera_view(scene, camera, p) for p in points]
    span = max(max(p.x for p in projected)-min(p.x for p in projected),
               max(p.y for p in projected)-min(p.y for p in projected))
    if span < .45 or span > .75 or min(p.x for p in projected) < .01 or max(p.x for p in projected) > .99 or min(p.y for p in projected) < .01 or max(p.y for p in projected) > .99:
        raise RuntimeError(f"Asset framing QA failed: projected span={span:.3f}")

    light_data = bpy.data.lights.new("AssetSmokeKey", type="AREA")
    light = bpy.data.objects.new("AssetSmokeKey", light_data)
    scene.collection.objects.link(light)
    light.location = center + Vector((1.5, -2.0, 3.0)) * radius
    light_data.energy = 1200
    light_data.shape = "DISK"
    light_data.size = max(radius * 3, 1)
    light.rotation_euler = (center - light.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output_path)
    scene.render.film_transparent = False
    bpy.ops.render.render(write_still=True)
    if not output_path.exists() or output_path.stat().st_size < 10000:
        raise RuntimeError("Smoke render output is missing or implausibly small")
    return round(span,4)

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
        frame_occupancy = render_smoke(meshes, render_path)
        results.append({
            "file": asset_path.name, "status": "passed",
            "mesh_objects": len(meshes), "armatures": len(armatures),
            "animation_actions": actions, "smoke_render": render_path.name,
            "projected_frame_occupancy": frame_occupancy
        })
        print(f"ASSET_IMPORT_PASS {asset_path.name}: meshes={len(meshes)} armatures={len(armatures)} actions={len(actions)}")
    if not results:
        raise RuntimeError("No GLB assets found for Blender import validation")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"blender_version": bpy.app.version_string, "results": results}, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
