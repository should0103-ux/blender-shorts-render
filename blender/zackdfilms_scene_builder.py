"""
Zackdfilms Blender Production Toolkit — non-destructive scene foundation.

Run with Blender's bundled Python:
  blender --background --python blender/zackdfilms_scene_builder.py -- --config production/shot_config.json

This is a configurable foundation, not a one-click photorealism guarantee.
It intentionally avoids deleting existing scene data or overwriting .blend files.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import traceback
from datetime import datetime, timezone

import bpy
from mathutils import Vector


TOOLKIT_VERSION = "0.1.0"


def cli_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--report", default="")
    return parser.parse_args(argv)


def load_config(path):
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Config root must be a JSON object")
    return data


def ensure_collection(name, parent=None):
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
    target = parent or bpy.context.scene.collection
    if collection.name not in target.children:
        target.children.link(collection)
    return collection


def link_object(obj, collection):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)
    return obj


def safe_name(value, fallback):
    value = str(value or fallback).strip()
    return "".join(ch if ch.isalnum() or ch in "_-" else "_" for ch in value)[:96]


def make_pbr_material(spec):
    name = safe_name(spec.get("name"), "MAT_ZF_Default")
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if shader is None:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        output = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None)
        if output is None:
            output = nodes.new("ShaderNodeOutputMaterial")
        material.node_tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])

    base = spec.get("base_color", [0.5, 0.5, 0.5, 1.0])
    if len(base) != 4:
        raise ValueError(f"{name}: base_color must have RGBA values")
    shader.inputs["Base Color"].default_value = [float(v) for v in base]
    shader.inputs["Metallic"].default_value = float(spec.get("metallic", 0.0))
    shader.inputs["Roughness"].default_value = float(spec.get("roughness", 0.5))
    if "ior" in spec and "IOR" in shader.inputs:
        shader.inputs["IOR"].default_value = float(spec["ior"])
    if "alpha" in spec and "Alpha" in shader.inputs:
        shader.inputs["Alpha"].default_value = float(spec["alpha"])
    material["zf_material_role"] = str(spec.get("role", "surface"))
    material["zf_reference_note"] = str(spec.get("reference_note", ""))
    return material


def add_primitive(spec, collection, materials):
    kind = str(spec.get("type", "cube")).lower()
    name = safe_name(spec.get("name"), f"ZF_{kind}")
    location = tuple(float(v) for v in spec.get("location", [0, 0, 0]))
    rotation = tuple(math.radians(float(v)) for v in spec.get("rotation_deg", [0, 0, 0]))
    scale = tuple(float(v) for v in spec.get("scale", [1, 1, 1]))

    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    elif kind == "uv_sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.5, location=location)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.5, depth=1, location=location)
    elif kind == "plane":
        bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=16, location=location)
    else:
        raise ValueError(f"Unsupported primitive type: {kind}")

    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = rotation
    obj.scale = scale
    link_object(obj, collection)
    obj["zf_asset_role"] = str(spec.get("role", "blockout"))
    obj["zf_reference_id"] = str(spec.get("reference_id", ""))
    mat_name = spec.get("material")
    if mat_name:
        if mat_name not in materials:
            raise ValueError(f"Unknown material '{mat_name}' on object '{name}'")
        obj.data.materials.append(materials[mat_name])
    bevel = spec.get("bevel")
    if bevel:
        modifier = obj.modifiers.new("ZF_Bevel", "BEVEL")
        modifier.width = float(bevel.get("width", 0.02))
        modifier.segments = int(bevel.get("segments", 3))
        modifier.limit_method = "ANGLE"
        obj.modifiers.new("ZF_WeightedNormals", "WEIGHTED_NORMAL")
    return obj


def aim_at(obj, target):
    direction = Vector(target) - obj.location
    if direction.length == 0:
        raise ValueError("Camera/light target cannot equal its location")
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_camera(spec, collection, frame_start, frame_end):
    camera_data = bpy.data.cameras.new(safe_name(spec.get("name"), "CAM_ZF_Main") + "_DATA")
    camera = bpy.data.objects.new(safe_name(spec.get("name"), "CAM_ZF_Main"), camera_data)
    collection.objects.link(camera)
    camera.location = tuple(float(v) for v in spec.get("location", [7, -9, 5]))
    camera_data.lens = float(spec.get("lens_mm", 50))
    camera_data.sensor_width = float(spec.get("sensor_width_mm", 36))
    camera_data.dof.use_dof = bool(spec.get("dof_enabled", False))
    camera_data.dof.aperture_fstop = float(spec.get("f_stop", 5.6))
    target = spec.get("target", [0, 0, 1])
    aim_at(camera, target)

    # Optional keyframed camera move. Each key is {frame, location, target}.
    move = spec.get("move", [])
    for key in move:
        frame = int(key["frame"])
        if frame < frame_start or frame > frame_end:
            raise ValueError("Camera move keyframe is outside the configured frame range")
        camera.location = tuple(float(v) for v in key["location"])
        aim_at(camera, key.get("target", target))
        camera.keyframe_insert(data_path="location", frame=frame, group="ZF_Camera_Move")
        camera.keyframe_insert(data_path="rotation_euler", frame=frame, group="ZF_Camera_Move")
    if camera.animation_data and camera.animation_data.action:
        for curve in camera.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "BEZIER"
    bpy.context.scene.camera = camera
    return camera


def build_lights(specs, collection):
    made = []
    for index, spec in enumerate(specs):
        kind = str(spec.get("type", "AREA")).upper()
        if kind not in {"AREA", "POINT", "SUN", "SPOT"}:
            raise ValueError(f"Unsupported light type: {kind}")
        data = bpy.data.lights.new(name=safe_name(spec.get("name"), f"ZF_Light_{index}"), type=kind)
        data.energy = float(spec.get("power_w", 1000))
        if kind == "AREA":
            data.shape = str(spec.get("shape", "DISK"))
            data.size = float(spec.get("size_m", 2.0))
        if kind == "SUN":
            data.angle = math.radians(float(spec.get("angle_deg", 0.5)))
        obj = bpy.data.objects.new(data.name, data)
        collection.objects.link(obj)
        obj.location = tuple(float(v) for v in spec.get("location", [4, -4, 5]))
        if "color" in spec:
            data.color = tuple(float(v) for v in spec["color"])
        aim_at(obj, spec.get("target", [0, 0, 0]))
        made.append(obj)
    return made


def configure_render(spec, frame_start, frame_end):
    scene = bpy.context.scene
    engine = str(spec.get("engine", "CYCLES")).upper()
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"}:
        raise ValueError(f"Unsupported render engine: {engine}")
    scene.render.engine = engine
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    scene.render.resolution_x = int(spec.get("resolution_x", 1080))
    scene.render.resolution_y = int(spec.get("resolution_y", 1920))
    scene.render.resolution_percentage = int(spec.get("resolution_percentage", 50))
    scene.render.fps = int(spec.get("fps", 30))
    scene.render.image_settings.file_format = str(spec.get("image_format", "PNG"))
    scene.render.film_transparent = bool(spec.get("transparent_film", False))
    scene.render.resolution_percentage = max(1, min(100, scene.render.resolution_percentage))

    if engine == "CYCLES":
        scene.cycles.samples = int(spec.get("samples", 64))
        scene.cycles.use_denoising = bool(spec.get("denoise", True))
        scene.cycles.max_bounces = int(spec.get("max_bounces", 8))
    scene.view_settings.view_transform = str(spec.get("view_transform", "AgX"))
    scene.view_settings.look = str(spec.get("look", "AgX - Medium High Contrast"))
    scene.view_settings.exposure = float(spec.get("exposure", 0.0))
    scene.view_settings.gamma = float(spec.get("gamma", 1.0))


def validate_scene(config):
    scene = bpy.context.scene
    errors = []
    warnings = []
    if scene.camera is None:
        errors.append("No active camera")
    if scene.frame_end <= scene.frame_start:
        errors.append("Invalid frame range")
    if scene.render.resolution_x < 16 or scene.render.resolution_y < 16:
        errors.append("Render resolution is too small")
    for obj in scene.objects:
        if obj.type == "MESH" and len(obj.data.polygons) == 0:
            warnings.append(f"Mesh has no polygons: {obj.name}")
        if any(not math.isfinite(v) for v in obj.location):
            errors.append(f"Non-finite object location: {obj.name}")
    return {"status": "fail" if errors else "pass", "errors": errors, "warnings": warnings,
            "object_count": len(scene.objects), "mesh_count": sum(o.type == "MESH" for o in scene.objects),
            "camera": scene.camera.name if scene.camera else None}


def write_report(path, config, validation, started):
    if not path:
        return
    report = {
        "toolkit_version": TOOLKIT_VERSION,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "started_utc": started,
        "blend_file": bpy.data.filepath or None,
        "blender_version": bpy.app.version_string,
        "config_name": config.get("project_name", "unnamed"),
        "validation": validation,
        "render": {"engine": bpy.context.scene.render.engine,
                   "resolution": [bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y],
                   "fps": bpy.context.scene.render.fps,
                   "frame_range": [bpy.context.scene.frame_start, bpy.context.scene.frame_end]},
    }
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)


def build(config):
    scene = bpy.context.scene
    frame_start = int(config.get("frame_start", 1))
    frame_end = int(config.get("frame_end", 90))
    if frame_end <= frame_start:
        raise ValueError("frame_end must be greater than frame_start")

    root_name = safe_name(config.get("project_name"), "Zackdfilms_Shot")
    root = ensure_collection(f"ZF_{root_name}")
    assets = ensure_collection("COL_Assets", root)
    cameras = ensure_collection("COL_Cameras", root)
    lights = ensure_collection("COL_Lighting", root)

    materials = {}
    for material_spec in config.get("materials", []):
        material = make_pbr_material(material_spec)
        materials[material.name] = material

    created = []
    for object_spec in config.get("objects", []):
        created.append(add_primitive(object_spec, assets, materials))

    camera = build_camera(config.get("camera", {}), cameras, frame_start, frame_end)
    build_lights(config.get("lights", []), lights)
    configure_render(config.get("render", {}), frame_start, frame_end)
    scene.frame_set(frame_start)
    scene["zf_project_name"] = root_name
    scene["zf_toolkit_version"] = TOOLKIT_VERSION
    scene["zf_reference_video_ids"] = json.dumps(config.get("reference_video_ids", []))
    return {"created_objects": [obj.name for obj in created], "camera": camera.name}


def main():
    args = cli_args()
    started = datetime.now(timezone.utc).isoformat()
    config = load_config(args.config)
    try:
        build_result = build(config)
        validation = validate_scene(config)
        validation["build"] = build_result
        write_report(args.report, config, validation, started)
        print(json.dumps(validation, indent=2))
        if validation["status"] != "pass":
            raise RuntimeError("Scene validation failed")
    except Exception:
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
