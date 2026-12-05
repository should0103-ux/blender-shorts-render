"""Shared Blender helpers, validation and safe collection management."""
from __future__ import annotations
import bpy
import math
from mathutils import Vector

def safe_name(value, fallback="ZF_Item"):
    value = str(value or fallback).strip()
    return "".join(c if c.isalnum() or c in "_-" else "_" for c in value)[:96]

def ensure_collection(name, parent=None):
    collection = bpy.data.collections.get(name)
    if collection is None:
        collection = bpy.data.collections.new(name)
    target = parent or bpy.context.scene.collection
    if collection.name not in target.children:
        target.children.link(collection)
    return collection

def link_only_to(obj, collection):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def finite_vector(values, label):
    result = tuple(float(v) for v in values)
    if len(result) != 3 or not all(math.isfinite(v) for v in result):
        raise ValueError(f"{label} must contain three finite numbers")
    return result

def aim_at(obj, target):
    direction = Vector(finite_vector(target, "target")) - obj.location
    if direction.length < 1e-8:
        raise ValueError("Object and aim target must not occupy the same point")
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def require_object(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise ValueError(f"Object not found: {name}")
    return obj


def action_fcurves(obj):
    """Return FCurves for legacy Actions and Blender 4.4+ layered Actions."""
    action = obj.animation_data.action if obj.animation_data else None
    if action is None:
        return []
    legacy = getattr(action, "fcurves", None)
    if legacy is not None:
        return list(legacy)
    slot = getattr(obj.animation_data, "action_slot", None)
    if slot is None:
        raise RuntimeError("Layered Action has no active action slot")
    curves = []
    for layer in action.layers:
        for strip in layer.strips:
            channelbag = strip.channelbag(slot)
            if channelbag is not None:
                curves.extend(list(channelbag.fcurves))
    if not curves:
        raise RuntimeError("No FCurves found in the active Action slot")
    return curves
