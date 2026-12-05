"""Technical scene QA. Visual fidelity still requires rendered-frame review."""
from __future__ import annotations
import bpy
import math

def inspect_scene():
    scene = bpy.context.scene
    errors, warnings, rows = [], [], []
    if scene.camera is None: errors.append("Active camera is missing")
    if scene.frame_end <= scene.frame_start: errors.append("Frame range is invalid")
    if scene.render.resolution_x < 16 or scene.render.resolution_y < 16: errors.append("Resolution is below minimum")
    for obj in scene.objects:
        row = {"name":obj.name,"type":obj.type,"location":list(obj.location),"scale":list(obj.scale)}
        if not all(math.isfinite(float(v)) for v in (*obj.location,*obj.scale)):
            errors.append(f"Non-finite transform: {obj.name}")
        if obj.type == "MESH":
            row["vertices"], row["polygons"] = len(obj.data.vertices), len(obj.data.polygons)
            row["materials"] = [m.name if m else None for m in obj.data.materials]
            if not obj.data.polygons: warnings.append(f"Mesh has no polygons: {obj.name}")
            if not obj.data.materials: warnings.append(f"Mesh has no material: {obj.name}")
        if obj.type == "ARMATURE":
            row["bones"] = len(obj.data.bones)
            if not obj.data.bones: warnings.append(f"Armature has no bones: {obj.name}")
        rows.append(row)
    if scene.camera and scene.camera.data.lens <= 0: errors.append("Camera lens must be positive")
    return {"status":"fail" if errors else "pass","errors":errors,"warnings":warnings,"blender_version":bpy.app.version_string,"render_engine":scene.render.engine,"frame_range":[scene.frame_start,scene.frame_end],"active_camera":scene.camera.name if scene.camera else None,"objects":rows}

def write_qa_report(report, path):
    import json, os
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as stream: json.dump(report, stream, indent=2)
    return path
