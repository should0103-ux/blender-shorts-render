"""Principled BSDF material setup with explicit color-space-safe texture loading."""
from __future__ import annotations
import bpy
import os
from .common import safe_name

def create_principled_material(spec):
    name = safe_name(spec.get("name"), "MAT_ZF_Surface")
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    if shader is None:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        output = next((n for n in nodes if n.type == "OUTPUT_MATERIAL"), None) or nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(shader.outputs["BSDF"], output.inputs["Surface"])
    shader.inputs["Base Color"].default_value = tuple(float(v) for v in spec.get("base_color", [0.5, 0.5, 0.5, 1]))
    shader.inputs["Metallic"].default_value = max(0.0, min(1.0, float(spec.get("metallic", 0))))
    shader.inputs["Roughness"].default_value = max(0.0, min(1.0, float(spec.get("roughness", 0.5))))
    if "IOR" in shader.inputs:
        shader.inputs["IOR"].default_value = max(1.0, float(spec.get("ior", 1.45)))
    mat["zf_surface_role"] = str(spec.get("role", "surface"))
    mat["zf_reference_note"] = str(spec.get("reference_note", ""))
    return mat

def load_image_texture(path, colorspace="sRGB"):
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    image = bpy.data.images.load(path, check_existing=True)
    image.colorspace_settings.name = colorspace
    return image

def assign_material(obj, material):
    if obj.type not in {"MESH", "CURVE", "FONT"}:
        raise TypeError(f"Cannot assign surface material to {obj.type}")
    if obj.data.materials:
        obj.data.materials[0] = material
    else:
        obj.data.materials.append(material)
    return obj
