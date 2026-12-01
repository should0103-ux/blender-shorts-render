"""Builds the whole 'Phone That Never Stopped Ringing' short in Blender (procedural, no external assets).
Usage: blender -b -P build_scene.py -- out.blend [fps]
Vertical 9:16. 36 s at 30 fps = 1080 frames.
"""
import bpy, math, sys, json, os, random
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "scene.blend"
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.frame_start, scene.frame_end = 1, 1080

# ---------------------------------------------------------------- helpers
def mat(name, col, rough=0.6, metal=0.0, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def put(obj, m, name=None):
    if name: obj.name = name
    if m: obj.data.materials.append(m)
    return obj

def box(name, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    return put(o, m, name)

def cyl(name, loc, r, h, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=r, depth=h, rotation=rot, vertices=verts)
    return put(bpy.context.active_object, m, name)

def sph(name, loc, r, m, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=r, segments=32, ring_count=16)
    o = bpy.context.active_object; o.scale = scale
    bpy.ops.object.shade_smooth()
    return put(o, m, name)

def area(name, loc, target, energy, size, color):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def point(name, loc, energy, color, radius=0.1):
    l = bpy.data.lights.new(name, "POINT"); l.energy = energy; l.color = color; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    return o

def parent_keep(child, parent):
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted()

# ---------------------------------------------------------------- world
world = bpy.data.worlds.new("Night"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.02, 0.05, 1); bg.inputs["Strength"].default_value = 1.0

# ---------------------------------------------------------------- materials
M_WALL = mat("Wall", (0.16, 0.18, 0.24), 0.9)
M_FLOOR = mat("Floor", (0.10, 0.065, 0.04), 0.4)
M_WOOD = mat("Wood", (0.28, 0.17, 0.09), 0.5)
M_DARK = mat("Dark", (0.03, 0.03, 0.04), 0.5)
M_METAL = mat("Metal", (0.7, 0.7, 0.72), 0.25, 1.0)
M_SKIN = mat("Skin", (0.78, 0.55, 0.42), 0.55)
M_SHIRT = mat("Shirt", (0.75, 0.75, 0.8), 0.8)
M_PANTS = mat("Pants", (0.1, 0.12, 0.2), 0.8)
M_FUR_D = mat("FurDark", (0.06, 0.04, 0.03), 0.9)
M_FUR_T = mat("FurTan", (0.42, 0.26, 0.11), 0.9)
M_BLOOD = mat("RedGlow", (0.8, 0.02, 0.02), 0.4, emit=(1, 0.05, 0.02), emit_strength=2.5)
M_GLASS_UI = mat("PhoneGlow", (0.02, 0.03, 0.05), 0.2, emit=(0.5, 0.8, 1.0), emit_strength=3.0)
M_GREEN = mat("PathGreen", (0, 1, 0.3), 0.3, emit=(0.1, 1, 0.3), emit_strength=6)
M_RED = mat("PathRed", (1, 0.1, 0.1), 0.3, emit=(1, 0.1, 0.1), emit_strength=6)
M_YELLOW = mat("Clue", (1, 0.85, 0.1), 0.3, emit=(1, 0.8, 0.1), emit_strength=8)
M_COUCH = mat("Couch", (0.12, 0.2, 0.32), 0.9)
M_RUG = mat("Rug", (0.35, 0.08, 0.1), 0.95)

# ---------------------------------------------------------------- house shell (open top, 2 rooms: living + kitchen)
# footprint x -5..5, y -4..4, wall 0.2, height 3
H = 3.0
box("Floor", (0, 0, -0.05), (10.4, 8.4, 0.1), M_FLOOR)
for nm, loc, sz in [("WallBack", (0, 4.1, H / 2), (10.4, 0.2, H)), ("WallL", (-5.1, 0, H / 2), (0.2, 8.4, H)),
                    ("WallR", (5.1, 0, H / 2), (0.2, 8.4, H)), ("WallFrontL", (-3.2, -4.1, H / 2), (3.6, 0.2, H)),
                    ("WallFrontR", (3.2, -4.1, H / 2), (3.6, 0.2, H)), ("WallFrontTop", (0, -4.1, 2.6), (3.0, 0.2, 0.8)),
                    ("Divider1", (0.5, 3.0, H / 2), (0.2, 2.0, H))]:
    box(nm, loc, sz, M_WALL)
ceil = box("Ceiling", (0, 0, H + 0.05), (10.4, 8.4, 0.1), M_DARK)

# front door (locked, with lock + key prop)
door = box("Door", (0, -4.0, 1.1), (1.5, 0.12, 2.2), M_WOOD)
box("Handle", (0.55, -3.92, 1.05), (0.06, 0.08, 0.2), M_METAL)
lock = cyl("Lock", (0.45, -3.93, 1.35), 0.07, 0.06, M_METAL, rot=(math.radians(90), 0, 0))
box("Bolt", (0.45, -3.9, 1.35), (0.05, 0.04, 0.16), M_METAL)

# living room furniture (left half)
box("Rug", (-2.6, 0.2, 0.01), (3.6, 2.6, 0.02), M_RUG)
box("CouchBase", (-3.4, 3.1, 0.35), (3.0, 1.0, 0.7), M_COUCH)
box("CouchBack", (-3.4, 3.55, 0.8), (3.0, 0.2, 0.9), M_COUCH)
box("CoffeeTable", (-2.6, 0.2, 0.25), (1.4, 0.8, 0.5), M_WOOD)
box("TVstand", (-4.9, 0.2, 0.3), (0.3, 2.2, 0.6), M_WOOD)
box("TV", (-4.85, 0.2, 1.0), (0.08, 1.6, 0.9), M_DARK)
# kitchen (right half)
box("Counter", (4.5, 2.0, 0.45), (1.0, 4.4, 0.9), M_WOOD)
box("CounterTop", (4.5, 2.0, 0.92), (1.1, 4.5, 0.06), mat("Marble", (0.3, 0.3, 0.34), 0.2))
box("Table", (2.6, 1.0, 0.38), (1.6, 1.0, 0.76), M_WOOD)
for dx in (-0.6, 0.6):
    for dy in (-0.35, 0.35):
        box("Leg", (2.6 + dx, 1.0 + dy, 0.2), (0.07, 0.07, 0.4), M_WOOD)
# kitchen floor tile patch where the phone lies
box("Tile", (2.6, -0.8, 0.005), (2.2, 2.0, 0.01), mat("Tile", (0.16, 0.17, 0.2), 0.3))

# window (back wall) with moonlight
box("WindowFrame", (-2.5, 3.98, 1.7), (1.6, 0.06, 1.2), M_DARK)
box("WindowGlow", (-2.5, 3.95, 1.7), (1.4, 0.02, 1.0), mat("Moon", (0.1, 0.2, 0.45), 0.2, emit=(0.15, 0.3, 0.7), emit_strength=2))

# ---------------------------------------------------------------- the victim on the kitchen floor
VX, VY = 2.6, -0.8
body = []
def vparts():
    z = 0.12
    body.append(sph("VTorso", (VX, VY, z + 0.08), 0.26, M_SHIRT, (1.0, 1.55, 0.5)))
    body.append(sph("VHead", (VX, VY + 0.62, z + 0.1), 0.15, M_SKIN, (1, 1.1, 1)))
    body.append(cyl("VNeck", (VX, VY + 0.46, z + 0.08), 0.06, 0.12, M_SKIN, rot=(math.radians(90), 0, 0)))
    for s, off in ((1, 0.34), (-1, -0.34)):
        body.append(cyl("VArm", (VX + off + s * 0.1, VY + 0.18, z + 0.04), 0.06, 0.62, M_SHIRT, rot=(math.radians(90), 0, math.radians(s * 12))))
        body.append(sph("VHand", (VX + off + s * 0.16, VY - 0.14, z + 0.04), 0.06, M_SKIN))
        body.append(cyl("VLeg", (VX + s * 0.14, VY - 0.78, z - 0.02), 0.09, 0.85, M_PANTS, rot=(math.radians(90), 0, 0)))
        body.append(box("VShoe", (VX + s * 0.14, VY - 1.28, z - 0.04), (0.14, 0.3, 0.1), M_DARK))
vparts()
vic = bpy.data.objects.new("Victim", None); scene.collection.objects.link(vic)
for o in body: parent_keep(o, vic)
# red glow decal + neck marks
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.95, fill_type="NGON", location=(VX, VY, 0.012))
glow = put(bpy.context.active_object, mat("GlowDisc", (1, 0.05, 0.05), 0.5, emit=(1, 0.05, 0.03), emit_strength=1.4, alpha=0.35), "RedDisc")
glow.data.materials[0].blend_method = "BLEND"
for i in range(3):
    box(f"NeckMark{i}", (VX + (i - 1) * 0.045, VY + 0.5, 0.2), (0.015, 0.05, 0.01), M_BLOOD)

# ---------------------------------------------------------------- phone (in 3D), screen is a plane we swap images on
PX, PY = VX - 0.9, VY + 0.1
phone = box("Phone", (PX, PY, 0.02), (0.38, 0.78, 0.04), M_DARK, rot=(0, 0, math.radians(28)))
screen_mat = bpy.data.materials.new("ScreenMat"); screen_mat.use_nodes = True
sn = screen_mat.node_tree.nodes; sl = screen_mat.node_tree.links
for n in list(sn): sn.remove(n)
tex = sn.new("ShaderNodeTexImage"); em = sn.new("ShaderNodeEmission"); out = sn.new("ShaderNodeOutputMaterial")
em.inputs["Strength"].default_value = 1.6
sl.new(tex.outputs["Color"], em.inputs["Color"]); sl.new(em.outputs["Emission"], out.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=1, location=(PX, PY, 0.043), rotation=(0, 0, math.radians(28)))
screen = bpy.context.active_object; screen.name = "PhoneScreen"; screen.scale = (0.34, 0.72, 1)
screen.data.materials.append(screen_mat)
SCREEN_TEX = tex
# 3-point phone glow light so the floor lights up when it rings
ring_light = point("RingLight", (PX, PY, 0.25), 0, (0.4, 0.7, 1.0), 0.05)

# ---------------------------------------------------------------- German Shepherd (stylised, jaw + tail + head rig by empties)
DOGX, DOGY = 3.6, 2.6
dog = bpy.data.objects.new("Dog", None); scene.collection.objects.link(dog); dog.location = (DOGX, DOGY, 0)
dparts = []
def dpart(o): parent_keep(o, dog); dparts.append(o); return o
dpart(sph("DBody", (DOGX, DOGY, 0.62), 0.32, M_FUR_T, (1.0, 2.0, 0.85)))
dpart(sph("DSaddle", (DOGX, DOGY, 0.74), 0.3, M_FUR_D, (0.95, 1.7, 0.6)))
dpart(sph("DChest", (DOGX, DOGY - 0.5, 0.65), 0.3, M_FUR_T, (0.95, 1, 1)))
for dx in (-0.16, 0.16):
    for dy, tag in ((-0.55, "F"), (0.55, "B")):
        dpart(cyl(f"DLeg{tag}", (DOGX + dx, DOGY + dy, 0.3), 0.065, 0.6, M_FUR_T))
        dpart(sph(f"DPaw{tag}", (DOGX + dx, DOGY + dy - 0.03, 0.04), 0.085, M_FUR_D, (1, 1.3, 0.6)))
head = bpy.data.objects.new("DogHead", None); scene.collection.objects.link(head)
head.location = (DOGX, DOGY - 0.82, 0.95); parent_keep(head, dog)
def hpart(o): parent_keep(o, head); return o
hpart(sph("DSkull", (DOGX, DOGY - 0.82, 0.97), 0.17, M_FUR_T, (1, 1.1, 1)))
hpart(sph("DSnout", (DOGX, DOGY - 1.0, 0.92), 0.1, M_FUR_D, (0.85, 1.6, 0.75)))
for s in (-1, 1):
    hpart(sph("DEye", (DOGX + s * 0.08, DOGY - 0.95, 1.01), 0.025, mat("EyeD", (0.02, 0.01, 0.0), 0.1)))
    e = hpart(box("DEar", (DOGX + s * 0.1, DOGY - 0.8, 1.17), (0.07, 0.04, 0.2), M_FUR_D, rot=(math.radians(-10), 0, math.radians(s * 12))))
hpart(sph("DNose", (DOGX, DOGY - 1.1, 0.95), 0.03, M_DARK))
jaw = bpy.data.objects.new("DogJaw", None); scene.collection.objects.link(jaw)
jaw.location = (DOGX, DOGY - 0.95, 0.88); parent_keep(jaw, head)
j = sph("DJaw", (DOGX, DOGY - 1.0, 0.86), 0.07, M_FUR_D, (0.8, 1.5, 0.5)); parent_keep(j, jaw)
tail = bpy.data.objects.new("DogTail", None); scene.collection.objects.link(tail)
tail.location = (DOGX, DOGY + 0.8, 0.7); parent_keep(tail, dog)
t = cyl("DTail", (DOGX, DOGY + 1.05, 0.62), 0.045, 0.6, M_FUR_D, rot=(math.radians(35), 0, 0)); parent_keep(t, tail)
# collar + leash on the floor
collar = cyl("Collar", (DOGX, DOGY - 0.68, 0.84), 0.12, 0.05, mat("Collar", (0.7, 0.05, 0.05), 0.4), rot=(math.radians(70), 0, 0))
parent_keep(collar, head)
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
leash = bpy.context.active_object; leash.name = "Leash"
leash.data.bevel_depth = 0.012; leash.data.materials.append(mat("LeashM", (0.05, 0.05, 0.05), 0.6))
sp = leash.data.splines[0]
sp.bezier_points[0].co = (DOGX, DOGY - 0.7, 0.8); sp.bezier_points[1].co = (VX + 0.5, VY + 0.5, 0.05)
for bp in sp.bezier_points: bp.handle_left_type = bp.handle_right_type = "AUTO"

# ---------------------------------------------------------------- detective (first-person hands only) + brother silhouette + key
# first-person rig: an empty with camera, arms are simple capsules we pose per shot
fp = bpy.data.objects.new("FPRig", None); scene.collection.objects.link(fp)
arm_objs = []
for s in (-1, 1):
    a = cyl("FPArm", (0, 0, 0), 0.05, 0.55, M_SHIRT, rot=(math.radians(90), 0, 0)); parent_keep(a, fp); arm_objs.append(a)
    h = sph("FPHand", (0, 0, 0), 0.065, M_SKIN, (1, 1.3, 0.8)); parent_keep(h, fp); arm_objs.append(h)
FP_ARM = [o for o in arm_objs if o.name.startswith("FPArm")]
FP_HAND = [o for o in arm_objs if o.name.startswith("FPHand")]

# brother silhouette outside the door
bro = bpy.data.objects.new("Brother", None); scene.collection.objects.link(bro)
bparts = [cyl("BT", (0, -5.2, 0.95), 0.2, 0.9, M_DARK), sph("BH", (0, -5.2, 1.6), 0.16, M_DARK),
          cyl("BL1", (-0.1, -5.2, 0.3), 0.08, 0.6, M_DARK), cyl("BL2", (0.1, -5.2, 0.3), 0.08, 0.6, M_DARK)]
for o in bparts: parent_keep(o, bro)
bro.hide_render = True
for o in bparts: o.hide_render = True

# ---------------------------------------------------------------- explanatory graphics: path lines, ? mark, key, clue rings
def path_curve(name, pts, m, depth=0.045):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = depth
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    ob = bpy.data.objects.new(name, cu); scene.collection.objects.link(ob); ob.data.materials.append(m)
    return ob, cu
# overhead map: dog path (green, quiet) vs intruder path (red) through the house
dogpath, dogcu = path_curve("DogPath", [(3.6, 2.3, 3.2), (3.6, 0.5, 3.2), (3.0, -0.8, 3.2)], M_GREEN)
intr, introcu = path_curve("IntruderPath", [(0.0, -6.0, 3.2), (0.0, -3.5, 3.2), (1.5, -1.6, 3.2), (2.6, -0.8, 3.2)], M_RED)
dogcu.bevel_factor_end = 0.0; introcu.bevel_factor_end = 0.0
# question mark + key (text objects, emissive)
bpy.ops.object.text_add(location=(0.3, -3.3, 2.1), rotation=(math.radians(90), 0, math.radians(180)))
qm = bpy.context.active_object; qm.name = "QMark"; qm.data.body = "?"; qm.data.size = 0.7; qm.data.extrude = 0.04
qm.data.align_x = "CENTER"; qm.data.materials.append(M_YELLOW); qm.scale = (0, 0, 0)
bpy.ops.object.text_add(location=(0.2, -3.3, 1.65), rotation=(math.radians(90), 0, math.radians(180)))
keyt = bpy.context.active_object; keyt.name = "KeyIcon"; keyt.data.body = "KEY?"; keyt.data.size = 0.22
keyt.data.align_x = "CENTER"; keyt.data.extrude = 0.02; keyt.data.materials.append(M_YELLOW); keyt.scale = (0, 0, 0)

# ---------------------------------------------------------------- lights (cinematic blue night, warm pools)
area("MoonFill", (-2.5, 3.6, 2.8), (0, 0, 0.5), 160, 4.0, (0.45, 0.6, 1.0))
area("KitchenWarm", (2.6, 1.0, 2.9), (VX, VY, 0), 110, 2.5, (1.0, 0.82, 0.6))
area("LivingBlue", (-2.5, 0.0, 2.9), (-2.5, 0.0, 0), 160, 4.0, (0.5, 0.65, 1.0))
area("HallBlue", (0, -2.8, 2.8), (0, -3.5, 1), 140, 3.0, (0.4, 0.55, 1.0))
area("KitchenBlue", (4, -0.5, 2.8), (2.6, -0.8, 0), 150, 4.0, (0.45, 0.6, 1.0))
area("OutsideFill", (0, -9, 5), (0, -3, 1), 900, 8.0, (0.4, 0.55, 1.0))
area("DogRim", (3.6, 3.5, 2.5), (DOGX, DOGY, 0.7), 220, 1.5, (0.7, 0.8, 1.0))
sun = bpy.data.lights.new("TopSun", "SUN"); sun.energy = 0.0
so = bpy.data.objects.new("TopSun", sun); scene.collection.objects.link(so)

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam)
scene.camera = cam
cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 36; cam_d.dof.use_dof = True

# ---------------------------------------------------------------- render
def setup_render(engine="CYCLES", samples=64):
    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.samples = samples; scene.cycles.use_denoising = True
        scene.cycles.device = "CPU"
    else:
        scene.eevee.taa_render_samples = samples
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
setup_render()

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SCENE SAVED", OUT, "objects:", len(bpy.data.objects))
