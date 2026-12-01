"""blender -b anim.blend -P render_frames.py -- outdir samples width start end [step_offset step]
Swaps the phone UI image per shot, renders PNG frames, skips existing."""
import bpy, sys, os, json
a = sys.argv[sys.argv.index("--") + 1:]
out, samples, width, f0, f1 = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
off, step = (int(a[5]), int(a[6])) if len(a) > 6 else (0, 1)
S = bpy.context.scene
S.render.resolution_x = width; S.render.resolution_y = int(round(width * 16 / 9 / 2) * 2)
S.render.resolution_percentage = 100
eng = os.environ.get("ENGINE", "CYCLES")
S.render.engine = eng
if eng == "CYCLES":
    S.cycles.samples = samples; S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "METAL", "NONE"):
            try:
                pref.compute_device_type = t; pref.get_devices()
                if t != "NONE" and any(d.type != "CPU" for d in pref.devices):
                    for d in pref.devices: d.use = True
                    S.cycles.device = "GPU"; break
            except Exception: continue
    except Exception as e: print("gpu setup", e)
    S.cycles.denoiser = "OPENIMAGEDENOISE"
else:
    S.eevee.taa_render_samples = samples
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath))), "tex")
if not os.path.isdir(TEX): TEX = os.path.join(os.path.dirname(os.path.abspath(bpy.data.filepath)), "tex")
imgs = {k: bpy.data.images.load(os.path.join(TEX, f"ui_{k}.png")) for k in ("call", "log", "msg", "contact")}
node = bpy.data.objects["PhoneScreen"].data.materials[0].node_tree.nodes["Image Texture"]
shots = json.loads(S["shot_frames"]); ui = {"detective_phone": "call", "call_log": "log", "contact": "contact", "messages": "msg"}
os.makedirs(out, exist_ok=True)
for f in range(f0 + off, f1 + 1, step):
    p = os.path.join(out, f"f{f:05d}.png")
    if os.path.exists(p): continue
    nm = next((n for a_, b_, n in shots if a_ <= f <= b_), "house_outside")
    node.image = imgs[ui.get(nm, "call")]
    S.frame_set(f); S.render.filepath = p
    bpy.ops.render.render(write_still=True); print("FRAME", f, flush=True)
