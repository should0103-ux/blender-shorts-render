"""Camera-path construction with focus target, lens metadata and sampled velocity report."""
from __future__ import annotations
import bpy
from mathutils import Vector
from .common import aim_at, safe_name

def create_camera_path(spec):
    name = safe_name(spec.get("name"), "CAM_ZF_Path")
    data = bpy.data.cameras.new(name + "_DATA")
    camera = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(camera)
    data.lens = float(spec.get("lens_mm", 50))
    data.sensor_width = float(spec.get("sensor_width_mm", 36))
    data.dof.use_dof = bool(spec.get("dof_enabled", False))
    data.dof.aperture_fstop = float(spec.get("f_stop", 4.0))
    keys = sorted(spec.get("keys", []), key=lambda item: int(item["frame"]))
    if len(keys) < 2:
        raise ValueError("Camera path needs at least two keys")
    samples, previous = [], None
    for key in keys:
        frame = int(key["frame"])
        if previous and frame <= previous[0]:
            raise ValueError("Camera keyframes must be strictly increasing")
        camera.location = Vector(key["location"])
        aim_at(camera, key["target"])
        camera.keyframe_insert(data_path="location", frame=frame, group="ZF_Camera_Path")
        camera.keyframe_insert(data_path="rotation_euler", frame=frame, group="ZF_Camera_Path")
        if previous:
            delta = frame - previous[0]
            distance = (Vector(key["location"]) - Vector(previous[1])).length
            samples.append({"from_frame": previous[0], "to_frame": frame, "distance_m": distance, "average_m_per_frame": distance / delta})
        previous = (frame, key["location"])
    action = camera.animation_data.action if camera.animation_data else None
    curves = getattr(action, "fcurves", None) if action else None
    if curves is None:
        raise RuntimeError("Camera Action API needs a version-specific FCurve adapter")
    for curve in curves:
        for point in curve.keyframe_points:
            point.interpolation = str(spec.get("interpolation", "BEZIER"))
    bpy.context.scene.camera = camera
    camera["zf_lens_mm"] = data.lens
    camera["zf_move_samples"] = str(samples)
    return {"camera": camera.name, "lens_mm": data.lens, "segments": samples}
