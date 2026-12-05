"""Named lighting rigs with physically meaningful watt/size configuration."""
from __future__ import annotations
import bpy
import math
from .common import aim_at, safe_name

def create_light_rig(specs, collection=None):
    made = []
    for index, spec in enumerate(specs):
        kind = str(spec.get("type", "AREA")).upper()
        if kind not in {"AREA", "POINT", "SUN", "SPOT"}:
            raise ValueError(f"Unsupported light type: {kind}")
        name = safe_name(spec.get("name"), f"LGT_ZF_{index}")
        data = bpy.data.lights.new(name + "_DATA", kind)
        data.energy = max(0.0, float(spec.get("power_w", 1000)))
        if kind == "AREA":
            data.shape = str(spec.get("shape", "DISK"))
            data.size = max(0.001, float(spec.get("size_m", 2)))
        elif kind == "SUN":
            data.angle = math.radians(float(spec.get("angle_deg", 0.5)))
        obj = bpy.data.objects.new(name, data)
        (collection or bpy.context.scene.collection).objects.link(obj)
        obj.location = tuple(float(v) for v in spec.get("location", [4,-4,5]))
        if "color" in spec:
            data.color = tuple(float(v) for v in spec["color"])
        aim_at(obj, spec.get("target", [0,0,0]))
        obj["zf_light_role"] = str(spec.get("role", "unassigned"))
        made.append(obj)
    return made

def configure_world(spec):
    world = bpy.context.scene.world or bpy.data.worlds.new("WORLD_ZF")
    bpy.context.scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = tuple(float(v) for v in spec.get("color", [0.05,0.05,0.05,1]))
    background.inputs["Strength"].default_value = max(0.0, float(spec.get("strength", 0.25)))
    return world
