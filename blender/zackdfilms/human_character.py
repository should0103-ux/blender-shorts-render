"""Character asset QA helpers for a human GLB imported into Blender."""
from __future__ import annotations
import bpy
import math


def inspect_human_character(root_collection=None):
    objects = list(root_collection.all_objects) if root_collection else list(bpy.context.scene.objects)
    meshes = [o for o in objects if o.type == "MESH"]
    armatures = [o for o in objects if o.type == "ARMATURE"]
    errors, warnings = [], []
    if not meshes:
        errors.append("No mesh geometry found")
    if not armatures:
        warnings.append("No armature found; character is not animation-ready")
    vertex_count = sum(len(o.data.vertices) for o in meshes)
    polygon_count = sum(len(o.data.polygons) for o in meshes)
    material_count = len({m.name for o in meshes for m in o.data.materials if m})
    uv_meshes = [o.name for o in meshes if not o.data.uv_layers]
    if uv_meshes:
        warnings.append("Meshes without UV layers: " + ", ".join(uv_meshes))
    if not material_count:
        warnings.append("No assigned materials found")
    for obj in meshes:
        if not all(math.isfinite(float(v)) for v in (*obj.location, *obj.scale)):
            errors.append("Non-finite transform: " + obj.name)
        if not len(obj.data.polygons):
            errors.append("Empty mesh: " + obj.name)
    bone_count = sum(len(r.data.bones) for r in armatures)
    if armatures and bone_count < 12:
        warnings.append("Armature has fewer than 12 bones; inspect skeleton completeness")
    return {
        "status": "fail" if errors else ("review" if warnings else "pass"),
        "errors": errors, "warnings": warnings,
        "mesh_objects": [o.name for o in meshes],
        "armatures": [r.name for r in armatures],
        "vertex_count": vertex_count, "polygon_count": polygon_count,
        "material_count": material_count, "bone_count": bone_count,
        "uv_missing_meshes": uv_meshes,
        "note": "Technical checks do not prove anatomy, topology quality, texture fidelity, skin shading or animation quality; rendered review is mandatory."
    }
