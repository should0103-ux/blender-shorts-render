"""Keyframe helpers, motion profiles and a basic reusable humanoid skeleton template."""
from __future__ import annotations
import bpy
import math
from mathutils import Vector

def set_interpolation(obj, interpolation="BEZIER"):
    if not obj.animation_data or not obj.animation_data.action:
        return 0
    action = obj.animation_data.action
    curves = getattr(action, "fcurves", None)
    if curves is None:
        raise RuntimeError("This Blender Action API requires a version-specific FCurve adapter")
    count = 0
    for curve in curves:
        for point in curve.keyframe_points:
            point.interpolation = interpolation
            if hasattr(point, "easing"):
                point.easing = "AUTO"
            count += 1
    return count

def animate_transform(obj, keys, interpolation="BEZIER"):
    if len(keys) < 2:
        raise ValueError("At least two transform keys are required")
    frames = [int(key["frame"]) for key in keys]
    if frames != sorted(set(frames)):
        raise ValueError("Animation keyframes must be strictly increasing")
    for key in keys:
        frame = int(key["frame"])
        if "location" in key:
            obj.location = Vector(key["location"])
            obj.keyframe_insert(data_path="location", frame=frame, group="ZF_Locomotion")
        if "rotation_deg" in key:
            obj.rotation_euler = [math.radians(float(v)) for v in key["rotation_deg"]]
            obj.keyframe_insert(data_path="rotation_euler", frame=frame, group="ZF_Locomotion")
        if "scale" in key:
            obj.scale = Vector(key["scale"])
            obj.keyframe_insert(data_path="scale", frame=frame, group="ZF_Locomotion")
    set_interpolation(obj, interpolation)
    return {"object": obj.name, "key_count": len(keys), "frame_range": [frames[0], frames[-1]]}

def create_basic_humanoid_armature(name="RIG_ZF_Humanoid", location=(0, 0, 0)):
    arm_data = bpy.data.armatures.new(name + "_DATA")
    rig = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(rig)
    rig.location = location
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones = {
        "root": ((0,0,0),(0,0,0.15),None), "pelvis": ((0,0,0.9),(0,0,1.15),"root"),
        "spine": ((0,0,1.0),(0,0,1.45),"pelvis"), "chest": ((0,0,1.4),(0,0,1.65),"spine"),
        "neck": ((0,0,1.62),(0,0,1.82),"chest"), "head": ((0,0,1.8),(0,0,2.1),"neck"),
        "upper_arm.L": ((0,0,1.55),(-0.32,0,1.35),"chest"), "forearm.L": ((-0.32,0,1.35),(-0.58,0,1.12),"upper_arm.L"),
        "hand.L": ((-0.58,0,1.12),(-0.68,0,1.08),"forearm.L"), "upper_arm.R": ((0,0,1.55),(0.32,0,1.35),"chest"),
        "forearm.R": ((0.32,0,1.35),(0.58,0,1.12),"upper_arm.R"), "hand.R": ((0.58,0,1.12),(0.68,0,1.08),"forearm.R"),
        "thigh.L": ((-0.12,0,0.95),(-0.14,0,0.52),"pelvis"), "shin.L": ((-0.14,0,0.52),(-0.14,0,0.1),"thigh.L"),
        "foot.L": ((-0.14,0,0.1),(-0.14,0.2,0.05),"shin.L"), "thigh.R": ((0.12,0,0.95),(0.14,0,0.52),"pelvis"),
        "shin.R": ((0.14,0,0.52),(0.14,0,0.1),"thigh.R"), "foot.R": ((0.14,0,0.1),(0.14,0.2,0.05),"shin.R")}
    made = {}
    for bone_name, (head, tail, parent) in bones.items():
        bone = arm_data.edit_bones.new(bone_name)
        bone.head, bone.tail = head, tail
        made[bone_name] = bone
        if parent:
            bone.parent = made[parent]
            bone.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.select_set(False)
    rig["zf_rig_status"] = "SKELETON_TEMPLATE_REQUIRES_CHARACTER_SPECIFIC_ADJUSTMENT"
    return rig

def parent_mesh_to_rig(mesh, rig, automatic_weights=True):
    if mesh.type != "MESH" or rig.type != "ARMATURE":
        raise TypeError("Expected mesh object and armature object")
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    if automatic_weights:
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    else:
        mesh.parent = rig
        modifier = mesh.modifiers.new("ZF_Armature", "ARMATURE")
        modifier.object = rig
    return mesh
