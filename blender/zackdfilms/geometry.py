"""Reusable measured blockout and hero-prop geometry builders."""
from __future__ import annotations
import bpy
from .common import ensure_collection, link_only_to, safe_name

def create_beveled_box(spec, collection=None):
    name = safe_name(spec.get("name"), "SM_ZF_Box")
    dims = tuple(float(v) for v in spec.get("dimensions_m", [1, 1, 1]))
    if len(dims) != 3 or min(dims) <= 0:
        raise ValueError("dimensions_m must be three positive values")
    bpy.ops.mesh.primitive_cube_add(size=1, location=spec.get("location", [0, 0, 0]))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if collection:
        link_only_to(obj, collection)
    bevel_width = float(spec.get("bevel_width_m", 0.01))
    if bevel_width > 0:
        bevel = obj.modifiers.new("ZF_Bevel", "BEVEL")
        bevel.width = min(bevel_width, min(dims) * 0.45)
        bevel.segments = max(1, min(12, int(spec.get("bevel_segments", 4))))
        bevel.limit_method = "ANGLE"
        normals = obj.modifiers.new("ZF_WeightedNormals", "WEIGHTED_NORMAL")
        normals.keep_sharp = True
    obj["zf_role"] = str(spec.get("role", "blockout"))
    obj["zf_dimensions_m"] = list(dims)
    obj["zf_reference_id"] = str(spec.get("reference_id", ""))
    return obj

def create_cylinder_detail(spec, collection=None):
    radius = float(spec.get("radius_m", 0.05))
    depth = float(spec.get("depth_m", 0.02))
    if radius <= 0 or depth <= 0:
        raise ValueError("Cylinder radius and depth must be positive")
    bpy.ops.mesh.primitive_cylinder_add(vertices=max(16, int(spec.get("vertices", 48))), radius=radius, depth=depth, location=spec.get("location", [0, 0, 0]))
    obj = bpy.context.object
    obj.name = safe_name(spec.get("name"), "SM_ZF_Detail")
    if collection:
        link_only_to(obj, collection)
    bevel = obj.modifiers.new("ZF_Edge_Break", "BEVEL")
    bevel.width = min(radius * 0.08, depth * 0.2)
    bevel.segments = 3
    obj["zf_role"] = str(spec.get("role", "secondary_detail"))
    return obj

def create_environment_blockout(spec, parent_collection=None):
    collection = ensure_collection(safe_name(spec.get("collection"), "COL_Environment"), parent_collection)
    objects = []
    for item in spec.get("boxes", []):
        objects.append(create_beveled_box(item, collection))
    for item in spec.get("cylinders", []):
        objects.append(create_cylinder_detail(item, collection))
    return objects
