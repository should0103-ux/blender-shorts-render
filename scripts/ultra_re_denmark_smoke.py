"""ULTRA-RE Denmark cloud runtime smoke test.
Creates and renders one genuine Blender 3D frame; this is an infrastructure test, not a final reconstruction.
Usage: blender -b -P this_file.py -- output_dir
"""
import bpy, sys, os, math, random
from mathutils import Vector
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["ultra_re_smoke"]
out = os.path.abspath(args[0]); os.makedirs(out, exist_ok=True)
random.seed(1807)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
def mat(name, color, rough=0.7, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    return m
bark=mat("weathered oak bark",(0.16,0.075,0.032)); leaf=mat("oak foliage",(0.10,0.22,0.075)); leaf2=mat("sunlit foliage",(0.23,0.34,0.09)); soil=mat("dark damp soil",(0.075,0.055,0.032)); brass=mat("acorn cap",(0.20,0.12,0.045)); acorn=mat("acorn",(0.42,0.19,0.055)); sea=mat("north sea",(0.018,0.075,0.12),0.24); steel=mat("naval steel",(0.19,0.25,0.29),0.32,0.72)
def cylinder_between(name,a,b,r1,r2,material,verts=12):
    mid=(Vector(a)+Vector(b))*0.5; vec=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=vec.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode="QUATERNION"; o.rotation_quaternion=vec.to_track_quat("Z","Y"); o.data.materials.append(material); return o
# ground + sea
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.12)); bpy.context.object.name="soil stage"; bpy.context.object.data.materials.append(soil)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,8,-0.25)); bpy.context.object.name="North Sea"; bpy.context.object.data.materials.append(sea)
# oak trunk and branching structure
cylinder_between("mature oak trunk",(0,0,0),(0,0,4.2),0.62,0.20,bark,20)
for i in range(11):
    a=i*2.399; z=1.6+(i%4)*0.55; end=(math.cos(a)*1.65,math.sin(a)*1.45,z+1.5)
    cylinder_between("oak limb",(0,0,z),end,0.20,0.055,bark,10)
# canopy clusters
for i in range(100):
    a=random.random()*math.tau; rad=random.uniform(0.25,2.55); z=random.uniform(3.4,6.6)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(0.42,0.88),location=(math.cos(a)*rad,math.sin(a)*rad,z))
    o=bpy.context.object; o.name="oak leaf cluster"; o.scale=(1.0,0.86,0.72); o.data.materials.append(leaf if i%4 else leaf2)
# acorn foreground
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=0.48,location=(-2.2,-1.0,0.42)); bpy.context.object.name="oak acorn"; bpy.context.object.scale=(0.72,0.72,1.25); bpy.context.object.data.materials.append(acorn)
bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=8,radius=0.26,location=(-2.2,-1.0,0.82)); bpy.context.object.name="acorn cap"; bpy.context.object.scale=(1.05,1.05,0.5); bpy.context.object.data.materials.append(brass)
# distant modern steel cargo-vessel silhouette
cylinder_between("ship keel",(2.3,7.0,0.0),(5.4,7.0,0.0),0.38,0.15,steel,16)
bpy.ops.mesh.primitive_cube_add(size=1,location=(3.8,7.0,0.55)); hull=bpy.context.object; hull.name="steel cargo vessel deck"; hull.scale=(2.5,0.55,0.34); hull.data.materials.append(steel)
bpy.ops.mesh.primitive_cube_add(size=1,location=(3.8,7.0,1.0)); bridge=bpy.context.object; bridge.name="cargo vessel bridge"; bridge.scale=(0.75,0.38,0.55); bridge.data.materials.append(steel)
# camera
bpy.ops.object.camera_add(location=(8,-13,8)); cam=bpy.context.object; cam.name="cinematic camera"
target=Vector((0,1.2,2.3)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=48; bpy.context.scene.camera=cam
# lighting
bpy.ops.object.light_add(type="AREA", location=(-5,-7,10)); key=bpy.context.object; key.data.energy=1600; key.data.shape="DISK"; key.data.size=7
bpy.ops.object.light_add(type="AREA", location=(4,3,7)); fill=bpy.context.object; fill.data.energy=900; fill.data.size=8
world=bpy.context.scene.world; world.color=(0.12,0.12,0.12)
scene=bpy.context.scene; scene.render.engine="BLENDER_EEVEE"; scene.eevee.taa_render_samples=32
scene.render.resolution_x=512; scene.render.resolution_y=910; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.join(out,"denmark_smoke.png")
scene.view_settings.view_transform="AgX"
bpy.ops.render.render(write_still=True)
print("ULTRA_RE_SMOKE_RENDER_OK",scene.render.filepath,flush=True)
