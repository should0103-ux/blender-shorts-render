"""Preview/review/final render profiles and output existence checks."""
from __future__ import annotations
import bpy
import os
PROFILES = {"preview":{"resolution_percentage":35,"samples":24,"denoise":True},"review":{"resolution_percentage":65,"samples":64,"denoise":True},"final":{"resolution_percentage":100,"samples":128,"denoise":True}}

def configure_profile(profile, base=None):
    if profile not in PROFILES:
        raise ValueError(f"Unknown render profile: {profile}")
    spec = dict(base or {})
    spec.update(PROFILES[profile])
    scene = bpy.context.scene
    engine = str(spec.get("engine", "CYCLES")).upper()
    if engine not in {"CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"}:
        raise ValueError(f"Unsupported engine: {engine}")
    scene.render.engine = engine
    scene.render.resolution_x = int(spec.get("resolution_x", 1080))
    scene.render.resolution_y = int(spec.get("resolution_y", 1920))
    scene.render.resolution_percentage = int(spec["resolution_percentage"])
    scene.render.fps = int(spec.get("fps", 30))
    scene.frame_start = int(spec.get("frame_start", 1))
    scene.frame_end = int(spec.get("frame_end", 90))
    if scene.frame_end <= scene.frame_start:
        raise ValueError("frame_end must be greater than frame_start")
    if engine == "CYCLES":
        scene.cycles.samples = int(spec["samples"])
        scene.cycles.use_denoising = bool(spec["denoise"])
        scene.cycles.max_bounces = int(spec.get("max_bounces", 8))
    scene.view_settings.view_transform = str(spec.get("view_transform", "AgX"))
    return {"engine":engine,"resolution":[scene.render.resolution_x,scene.render.resolution_y],"percentage":scene.render.resolution_percentage,"samples":spec["samples"]}

def render_still(output_path, frame=None):
    if not output_path or os.path.exists(output_path):
        raise FileExistsError("Output path is empty or already exists; refusing to overwrite")
    scene = bpy.context.scene
    if frame is not None:
        scene.frame_set(int(frame))
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    scene.render.filepath = output_path
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError("Render returned without a verified output image")
    return {"path":output_path,"bytes":os.path.getsize(output_path),"frame":scene.frame_current}
