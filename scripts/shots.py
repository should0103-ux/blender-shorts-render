"""Keys every frame: cameras per shot, props, dog, phone screens, path reveal. Run on scene.blend.
blender -b scene.blend -P shots.py -- out_anim.blend
"""
import bpy, math, sys, os
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "anim.blend"
FPS = 30
S = bpy.context.scene
ROOT = bpy.path.abspath("//..") if bpy.data.filepath else os.getcwd()
TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath or "."))), "tex") if bpy.data.filepath else "tex"
if not os.path.isdir(TEX): TEX = os.path.join(os.getcwd(), "tex")
O = bpy.data.objects
cam, camd = O["Cam"], O["Cam"].data
VX, VY = 2.6, -0.8

def aim(loc, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y"); e = q.to_euler(); e.rotate_axis("Z", 0); return e

# image per phone UI (hidden planes swap by visibility via the texture node)
imgs = {k: bpy.data.images.load(os.path.join(TEX, f"ui_{k}.png")) for k in ("call", "log", "msg", "contact")}
tex_node = O["PhoneScreen"].data.materials[0].node_tree.nodes["Image Texture"]

# (start sec, end sec, name, cam0, tgt0, lens0, cam1, tgt1, lens1, fstop)
SHOTS = [
 (0.0, 3.7, "house_outside",  (-7.0, -12.0, 9.0), (0.0, -0.5, 0.8), 30, (-4.0, -10.0, 8.0), (0.0, -0.5, 0.8), 34, 16),
 (3.7, 6.2, "phone_floor",    (PHONE := (0.9, -1.9, 0.75)), (1.7, -0.7, 0.03), 34, (1.1, -1.6, 0.45), (1.7, -0.7, 0.03), 44, 6),
 (6.2, 9.6, "body_reveal",    (3.8, -2.4, 0.9), (VX, VY, 0.15), 30, (3.5, -1.9, 0.55), (VX, VY + 0.2, 0.15), 36, 3.5),
 (9.6, 12.0, "door_lock",     (0.55, -2.4, 1.45), (0.45, -3.9, 1.35), 40, (0.5, -3.1, 1.42), (0.45, -3.9, 1.35), 58, 6),
 (12.0, 15.4, "door_clue",    (1.6, 0.4, 1.7), (0.3, -3.6, 1.6), 26, (1.2, -0.6, 1.65), (0.3, -3.6, 1.6), 30, 9),
 (15.4, 19.0, "dog_silent",   (3.4, -2.6, 1.3), (3.6, 2.0, 0.7), 30, (3.5, -1.6, 1.2), (3.6, 2.0, 0.75), 36, 8),
 (19.0, 22.9, "overhead_map", (1.0, 0.0, 12.5), (1.0, 0.0, 0), 18, (1.0, 0.0, 9.5), (1.0, 0.0, 0), 22, 11),
 (22.9, 25.2, "detective_phone", (0.0, 0.0, 0.0), (0, 0, 0), 38, (0, 0, 0), (0, 0, 0), 46, 2.4),
 (25.2, 27.7, "call_log",     (0, 0, 0), (0, 0, 0), 46, (0, 0, 0), (0, 0, 0), 56, 2.2),
 (27.7, 29.2, "contact",      (0, 0, 0), (0, 0, 0), 50, (0, 0, 0), (0, 0, 0), 60, 2.2),
 (29.2, 33.2, "messages",     (0, 0, 0), (0, 0, 0), 46, (0, 0, 0), (0, 0, 0), 56, 2.2),
 (33.2, 36.0, "dog_tail",     (3.5, -2.0, 1.3), (3.6, 2.6, 0.7), 30, (3.4, -1.0, 1.2), (3.6, 2.6, 0.75), 36, 8),
]
UI_FOR = {"detective_phone": "call", "call_log": "log", "contact": "contact", "messages": "msg"}

def kf(obj, path, frame, val, interp="BEZIER"):
    setattr(obj, path, val); obj.keyframe_insert(path, frame=frame)

# phone-hold camera positions (first-person looking at the phone in hand)
HAND = Vector((PHX := 1.7, -0.9, 0.9))

def cam_pose(frame, loc, tgt, lens, fstop):
    cam.location = loc; cam.rotation_euler = aim(loc, tgt)
    cam.keyframe_insert("location", frame=frame); cam.keyframe_insert("rotation_euler", frame=frame)
    camd.lens = lens; camd.keyframe_insert("lens", frame=frame)
    camd.dof.aperture_fstop = fstop; camd.dof.keyframe_insert("aperture_fstop", frame=frame)
    camd.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; camd.dof.keyframe_insert("focus_distance", frame=frame)

PHONE_UI_LOC = Vector((2.0, -1.3, 1.0))   # phone held by the detective, in front of the first-person camera
phone, screen = O["Phone"], O["PhoneScreen"]
phone_rest = (phone.location.copy(), phone.rotation_euler.copy(), screen.location.copy(), screen.rotation_euler.copy(), screen.scale.copy())

for i, (t0, t1, name, c0, g0, l0, c1, g1, l1, fs) in enumerate(SHOTS):
    f0, f1 = int(round(t0 * FPS)) + 1, int(round(t1 * FPS))
    if name in UI_FOR:
        # phone raised in front of camera: camera stays at the detective's eyes, phone is held up
        eye = Vector((1.2, 3.0, 1.55)); look = Vector((1.2, 1.8, 1.45))
        c0, g0 = eye, look
        d = 0.55 if name != "messages" else 0.5
        c1, g1 = eye + Vector((0, 0.10, -0.02)), look
    if name in UI_FOR: fs = 11
    cam_pose(f0, c0, g0, l0, fs)
    cam_pose(f1, c1, g1, l1, fs)
    # hard cut: constant interpolation between shots handled by the key at f1+1
    if name in UI_FOR:
        # place phone + screen in front of the camera for this shot, keyed
        fwd = (look - eye).normalized(); pos = eye + fwd * 0.55 + Vector((0, 0, -0.06))
        for fr in (f0 - 1 if f0 > 1 else f0, f0):
            phone.location = pos; screen.location = pos + Vector((0, -0.003, 0))
        # orient: local +Z (plane normal / screen face) toward the camera, local +Y = world up (phone top)
        zloc = (eye - pos).normalized()
        yloc = Vector((0, 0, 1)); xloc = yloc.cross(zloc).normalized(); yloc = zloc.cross(xloc).normalized()
        from mathutils import Matrix
        rot = Matrix((xloc, yloc, zloc)).transposed().to_euler()
        phone.rotation_euler = rot; screen.rotation_euler = rot
        screen.scale = (0.19, 0.4, 1); phone.scale = (0.19, 0.4, 0.02)
        phone.location = pos - zloc * 0.03
        screen.location = pos + zloc * 0.0
        for ob in (phone, screen):
            ob.keyframe_insert("location", frame=f0); ob.keyframe_insert("rotation_euler", frame=f0); ob.keyframe_insert("scale", frame=f0)
            ob.keyframe_insert("location", frame=f1); ob.keyframe_insert("rotation_euler", frame=f1); ob.keyframe_insert("scale", frame=f1)
        pass
    else:
        # phone sits on the floor during other shots
        for ob, (pl, pr, sl, sr, ss) in ((phone, (phone_rest[0], phone_rest[1], None, None, None)),):
            pass
        phone.location, phone.rotation_euler, phone.scale = phone_rest[0], phone_rest[1], (0.19, 0.39, 0.02)
        screen.location, screen.rotation_euler, screen.scale = phone_rest[2], phone_rest[3], phone_rest[4]
        for ob in (phone, screen):
            ob.keyframe_insert("location", frame=f0); ob.keyframe_insert("rotation_euler", frame=f0); ob.keyframe_insert("scale", frame=f0)
            ob.keyframe_insert("location", frame=f1); ob.keyframe_insert("rotation_euler", frame=f1); ob.keyframe_insert("scale", frame=f1)

# make everything cut hard (CONSTANT) between shots; camera moves LINEAR inside a shot
def all_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves"): return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out.extend(cb.fcurves)
    return out
for ob in (cam, phone, screen):
    for fc in all_fcurves(ob):
        for k in fc.keyframe_points: k.interpolation = "LINEAR" if (ob is cam and "location" in fc.data_path or "rotation" in fc.data_path and ob is cam) else "CONSTANT"
for fc in all_fcurves(camd):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ---- phone screen image swap: drive image by frame with per-shot driver-free approach = baked via handler list stored on scene
S["ui_swap"] = {str(int(round(s[0] * FPS)) + 1): UI_FOR.get(s[2], "call") for s in SHOTS}
import json
S["shot_frames"] = json.dumps([(int(round(s[0] * FPS)) + 1, int(round(s[1] * FPS)), s[2]) for s in SHOTS])

# ---- ring light pulse (3:00 AM ringing) in shots 1-2 and glow flicker
rl = O["RingLight"]
for fr in range(1, 190, 10):
    rl.data.energy = 220 if (fr // 10) % 2 == 0 else 0; rl.data.keyframe_insert("energy", frame=fr)

# ---- dog: head turn, jaw tiny movement, tail wag at the end
dogh, tail, jaw = O["DogHead"], O["DogTail"], O["DogJaw"]
for fr in range(int(15.4 * FPS), int(33.2 * FPS)):
    dogh.rotation_euler = (0, 0, math.sin(fr * 0.05) * 0.04); dogh.keyframe_insert("rotation_euler", frame=fr)
t_wag = int(33.2 * FPS)
for fr in range(t_wag, 1081):
    tail.rotation_euler = (0, 0, math.sin((fr - t_wag) * 0.9) * 0.7); tail.keyframe_insert("rotation_euler", frame=fr)
dogh.rotation_euler = (0, 0, 0)

# ---- clue graphics: ? mark pops at door shots, key text pops, path curves draw in
def pop(ob, f_in, f_out, s=1.0):
    ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=f_in - 1)
    ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f_in + 6)
    ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f_out)
    ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=f_out + 1)
pop(O["QMark"], int(12.4 * FPS), int(15.0 * FPS))
pop(O["KeyIcon"], int(10.2 * FPS), int(11.6 * FPS))
dp, ip = O["DogPath"].data, O["IntruderPath"].data
f19 = int(19.0 * FPS)
for cu, a, b in ((ip, f19 + 5, f19 + 55), (dp, f19 + 40, f19 + 85)):
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=a)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=b)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=int(22.9 * FPS))
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=int(22.9 * FPS) + 1)
# hide house roof during the overhead map shot only
ceil = O["Ceiling"]
ceil.hide_render = True; ceil.keyframe_insert("hide_render", frame=1)
ceil.hide_render = True; ceil.keyframe_insert("hide_render", frame=112)
ceil.hide_render = False; ceil.keyframe_insert("hide_render", frame=113)
ceil.hide_render = False; ceil.keyframe_insert("hide_render", frame=f19 - 2)
ceil.hide_render = True; ceil.keyframe_insert("hide_render", frame=f19 - 1)
ceil.hide_render = True; ceil.keyframe_insert("hide_render", frame=int(22.9 * FPS))
ceil.hide_render = False; ceil.keyframe_insert("hide_render", frame=int(22.9 * FPS) + 1)
# paths only exist in the map shot
for nm in ("DogPath", "IntruderPath"):
    ob = O[nm]; ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=f19)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=int(22.9 * FPS) + 1)
# brother silhouette outside the door in the final message shot
bro = O["Brother"]
for ob in [bro] + list(bro.children):
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)

tex_node.image = imgs["call"]
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM SAVED", OUT)
