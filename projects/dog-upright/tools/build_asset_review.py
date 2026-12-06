#!/usr/bin/env python3
"""Import downloaded Dog Upright GLBs into Blender, render per-asset previews, and save a review .blend."""
import argparse, json, math, os, sys
from pathlib import Path
import bpy
from mathutils import Vector

def parse_args():
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--asset-dir", required=True)
    p.add_argument("--preview-dir", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--blend-output", required=True)
    return p.parse_args(argv)

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.materials, bpy.data.actions, bpy.data.collections):
        for datablock in list(datablocks):
            if datablock.users == 0 and datablock.name != "Collection":
                datablocks.remove(datablock)

def bounds(objects):
    pts = [obj.matrix_world @ Vector(corner) for obj in objects if obj.type == "MESH" for corner in obj.bound_box]
    if not pts:
        raise RuntimeError("No mesh bounds found")
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, (lo+hi)*0.5

def remove_render_rig():
    for obj in list(bpy.context.scene.objects):
        if obj.name.startswith(("ASSET_REVIEW_CAMERA", "ASSET_REVIEW_LIGHT", "ASSET_REVIEW_GROUND")):
            bpy.data.objects.remove(obj, do_unlink=True)

def setup_render(objects, output_path):
    scene=bpy.context.scene
    lo,hi,center=bounds(objects)
    extent=max((hi-lo).x,(hi-lo).y,(hi-lo).z,0.01)
    # Imported GLB files are Y-up in source; Blender's importer converts to Z-up.
    direction=Vector((3.0,-5.0,2.6)).normalized()
    cam_data=bpy.data.cameras.new("ASSET_REVIEW_CAMERA")
    cam=bpy.data.objects.new("ASSET_REVIEW_CAMERA",cam_data)
    scene.collection.objects.link(cam)
    cam.location=center+direction*extent*3.0
    cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler()
    cam_data.type="ORTHO"
    cam_data.ortho_scale=extent*1.55
    cam_data.clip_start=0.001
    cam_data.clip_end=max(extent*20,100)
    scene.camera=cam

    light_data=bpy.data.lights.new("ASSET_REVIEW_LIGHT","AREA")
    light=bpy.data.objects.new("ASSET_REVIEW_LIGHT",light_data)
    scene.collection.objects.link(light)
    light.location=center+Vector((extent*1.3,-extent*1.8,extent*2.4))
    light_data.energy=2200
    light_data.shape="DISK"
    light_data.size=extent*2.0
    light.rotation_euler=(center-light.location).to_track_quat("-Z","Y").to_euler()

    ground_mesh=bpy.data.meshes.new("ASSET_REVIEW_GROUND")
    ground_mesh.from_pydata([(-extent*4,-extent*4,lo.z-0.03),(extent*4,-extent*4,lo.z-0.03),(extent*4,extent*4,lo.z-0.03),(-extent*4,extent*4,lo.z-0.03)],[],[(0,1,2,3)])
    ground=bpy.data.objects.new("ASSET_REVIEW_GROUND",ground_mesh)
    scene.collection.objects.link(ground)
    mat=bpy.data.materials.new("ASSET_REVIEW_GROUND_MAT")
    mat.diffuse_color=(0.12,0.14,0.17,1)
    ground.data.materials.append(mat)

    scene.render.engine="BLENDER_WORKBENCH"
    scene.render.resolution_x=512
    scene.render.resolution_y=512
    scene.render.resolution_percentage=100
    scene.display.shading.light="STUDIO"
    scene.display.shading.color_type="TEXTURE"
    scene.display.shading.background_type="WORLD"
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type="WORLD"
    scene.display.shading.curvature_ridge_factor=1.1
    scene.display.shading.curvature_valley_factor=1.0
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.film_transparent=False
    scene.render.filepath=str(output_path)
    scene.view_settings.view_transform="AgX"
    if scene.world is None:
        scene.world=bpy.data.worlds.new("AssetReviewWorld")
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(0.035,0.045,0.06,1)
    bg.inputs["Strength"].default_value=0.35
    bpy.ops.render.render(write_still=True)
    remove_render_rig()

def main():
    args=parse_args()
    asset_dir=Path(args.asset_dir).resolve()
    preview_dir=Path(args.preview_dir).resolve()
    preview_dir.mkdir(parents=True,exist_ok=True)
    clear_scene()
    scene=bpy.context.scene
    scene.render.resolution_percentage=100
    records=[]
    imported_collections=[]
    for file in sorted(asset_dir.glob("*.glb")):
        before=set(bpy.data.objects.keys())
        bpy.ops.import_scene.gltf(filepath=str(file))
        new_objects=[o for o in bpy.data.objects if o.name not in before]
        meshes=[o for o in new_objects if o.type=="MESH" and len(o.data.polygons)>0]
        armatures=[o for o in new_objects if o.type=="ARMATURE"]
        if not meshes:
            records.append({"file":file.name,"status":"failed","reason":"No mesh imported"})
            continue
        lo,hi,center=bounds(meshes)
        dims=hi-lo
        tri=sum(len(o.data.polygons) for o in meshes)
        collection=bpy.data.collections.new(file.stem)
        scene.collection.children.link(collection)
        for obj in new_objects:
            for old in list(obj.users_collection):
                old.objects.unlink(obj)
            collection.objects.link(obj)
        imported_collections.append(collection)
        # Hide all previously imported assets while making the per-asset preview.
        for other in imported_collections:
            for obj in other.objects:
                obj.hide_render=(other != collection)
        preview=preview_dir/(file.stem+"_blender.png")
        setup_render(meshes,preview)
        # Keep source scale and local geometry unchanged; arrange collections in a review gallery.
        col_index=len(imported_collections)-1
        offset=Vector(((col_index%3)*5.0, (col_index//3)*5.0, 0.0))
        for obj in collection.objects:
            if obj.parent is None:
                obj.location += offset
            obj.hide_render=False
        records.append({
            "file":file.name,"status":"imported","preview":preview.name,
            "mesh_objects":len(meshes),"triangles":tri,"armatures":len(armatures),
            "dimensions_m":[round(v,5) for v in dims],
            "materials":sorted({m.name for o in meshes for m in o.data.materials if m}),
            "actions":[a.name for a in bpy.data.actions],
            "source_sha256":None
        })
    if not any(r["status"]=="imported" for r in records):
        raise RuntimeError("No GLB assets imported successfully")
    # Save all imported assets in one review project with separate collections.
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.blend_output).resolve()))
    report={
        "blender_version":bpy.app.version_string,
        "project":"Dog That Learned To Walk Upright",
        "render_engine":"BLENDER_WORKBENCH_TEXTURE",
        "imported_asset_count":sum(r["status"]=="imported" for r in records),
        "results":records
    }
    Path(args.report).parent.mkdir(parents=True,exist_ok=True)
    Path(args.report).write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print(f"ASSET_IMPORT_FATAL: {exc}", file=sys.stderr)
        sys.exit(1)
