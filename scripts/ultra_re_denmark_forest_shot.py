"""ULTRA-RE: 5-second animated oak-forest reveal shot - cloud workflow v2, Blender 5.2.
This is a real 3D shot milestone, not a full-video claim.
"""
import bpy, math, os, sys, random
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["ultra_re_forest"]
out=os.path.abspath(args[0]); os.makedirs(out,exist_ok=True); random.seed(9001)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def material(name,color,rough=.8,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
 return m
bark=material("Oak bark - warm weathered brown",(.105,.043,.018))
leafm=[material("Oak leaves deep green",(.045,.16,.035)),material("Oak leaves sunlit green",(.12,.27,.055)),material("Oak leaves olive",(.19,.29,.065))]
grass=material("Meadow",(.075,.19,.045))
def branch(a,b,r1,r2,ma):
 v=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
 bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=r1,radius2=r2,depth=v.length,location=mid)
 o=bpy.context.object; o.rotation_mode="QUATERNION"; o.rotation_quaternion=v.to_track_quat("Z","Y"); o.data.materials.append(ma)
 for p in o.data.polygons:p.use_smooth=True
 return o
def make_tree(x,y,s=1):
 branch((x,y,0),(x,y,4.0*s),.34*s,.12*s,bark)
 for j in range(9):
  ang=j*2.399; z=(1.8+(j%3)*.52)*s; end=(x+math.cos(ang)*1.8*s,y+math.sin(ang)*1.65*s,z+1.55*s)
  branch((x,y,z),end,.14*s,.035*s,bark)
 for k in range(85):
  ang=random.random()*math.tau; rad=random.uniform(.2,2.35)*s; z=random.uniform(3.5,6.5)*s
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=random.uniform(.28,.62)*s,location=(x+math.cos(ang)*rad,y+math.sin(ang)*rad,z))
  o=bpy.context.object; o.name="individual rounded oak foliage mass"; o.scale=(random.uniform(.85,1.35),random.uniform(.8,1.2),random.uniform(.75,1.2))
  o.data.materials.append(random.choice(leafm))
  for p in o.data.polygons:p.use_smooth=True
# foreground hero oak and dense layered forest
make_tree(0,1,1.15)
for x,y,s in [(-4,5,1.0),(4,6,1.05),(-7,10,.9),(7,11,1.0),(-2,13,.85),(2,15,.9),(-10,17,.85),(10,19,.9),(-5,22,.8),(5,24,.85),(-13,27,.75),(13,29,.8)]:
 make_tree(x,y,s)
# meadow ground
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,10,-.15)); ground=bpy.context.object; ground.name="rolling Danish meadow"; ground.data.materials.append(grass)
# distant rolling green ridges
for i in range(4):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=((i-1.5)*12,32+i*4,1.0))
 h=bpy.context.object; h.name="distant soft green hill"; h.scale=(12,8,2.8); h.data.materials.append(grass)
 for p in h.data.polygons:p.use_smooth=True
# camera begins near trunk then reveals the forest
bpy.ops.object.camera_add(location=(1.0,-11.0,3.0)); cam=bpy.context.object; cam.data.lens=42; bpy.context.scene.camera=cam
def aim(loc,target):
 cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
aim((1.2,-10.5,3.4),(0,0.5,4.2)); cam.keyframe_insert(data_path="location",frame=1); cam.keyframe_insert(data_path="rotation_euler",frame=1)
aim((0,-5.5,6.0),(0,11,4.5)); cam.keyframe_insert(data_path="location",frame=150); cam.keyframe_insert(data_path="rotation_euler",frame=150)
# sun and large soft fill
bpy.ops.object.light_add(type="SUN",location=(-8,-5,14)); sun=bpy.context.object; sun.data.energy=2.2; sun.rotation_euler=(math.radians(25),math.radians(-25),math.radians(-28))
bpy.ops.object.light_add(type="AREA",location=(4,-4,10)); fill=bpy.context.object; fill.data.energy=1800; fill.data.shape="DISK"; fill.data.size=9
scene=bpy.context.scene; scene.render.engine="BLENDER_EEVEE"; scene.eevee.taa_render_samples=16
scene.frame_start=1; scene.frame_end=150; scene.render.fps=30
scene.render.resolution_x=512; scene.render.resolution_y=910; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.join(out,"frame_####")
scene.render.image_settings.color_mode="RGB"; scene.view_settings.view_transform="AgX"
scene.world.color=(.22,.28,.34)
for frame in range(1,151): scene.frame_set(frame); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
print("ULTRA_RE_FOREST_150_FRAMES_OK",flush=True)
