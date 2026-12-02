"""Build the first-reference ant/yogurt short: jar, cloth, ant nest, retrieval, taste, contamination reveal.
Blender 5.2 background: blender -b -P scripts/build_ant_yogurt_reference.py -- ant_yogurt.blend
"""
import bpy, math, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
OUT=argv[0] if argv else "ant_yogurt.blend"
FPS=24; DURATION=33; END=FPS*DURATION
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.fps=FPS; S.frame_start=1; S.frame_end=END
S.render.resolution_x=720; S.render.resolution_y=1280; S.render.resolution_percentage=100
S.render.engine="BLENDER_EEVEE_NEXT"; S.eevee.taa_render_samples=32
S.render.image_settings.file_format="PNG"
S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
def material(n,c,r=.55,metal=0,em=None,es=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=r; p.inputs["Metallic"].default_value=metal
 if em: p.inputs["Emission Color"].default_value=(*em,1); p.inputs["Emission Strength"].default_value=es
 return m
def assign(o,m): o.data.materials.append(m); return o
def cube(n,loc,scale,m,bevel=.06):
 bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); assign(o,m)
 if bevel:
  mod=o.modifiers.new("Soft bevel","BEVEL"); mod.width=bevel; mod.segments=3
  o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 return o
def sphere(n,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc); o=bpy.context.object; o.name=n; o.scale=scale; bpy.ops.object.shade_smooth(); return assign(o,m)
def cylinder(n,loc,r,depth,m,verts=32):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc); o=bpy.context.object; o.name=n; assign(o,m); o.modifiers.new("Weighted normals","WEIGHTED_NORMAL"); return o
def key(o,fr,loc=None,rot=None,scale=None):
 if loc is not None: o.location=loc; o.keyframe_insert("location",frame=fr)
 if rot is not None: o.rotation_euler=rot; o.keyframe_insert("rotation_euler",frame=fr)
 if scale is not None: o.scale=scale; o.keyframe_insert("scale",frame=fr)
def aim(cam,loc,tgt):
 cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
camdata=bpy.data.cameras.new("Cinematic camera"); cam=bpy.data.objects.new("Cinematic camera",camdata); S.collection.objects.link(cam); S.camera=cam; camdata.lens=42
# palette
blue=material("Studio teal",(0.025,.42,.55),.35); blue2=material("Backdrop blue",(.02,.18,.28),.8)
skin=material("Warm skin",(.72,.43,.28),.52); coat=material("Lab coat",(.83,.9,.93),.75); pants=material("Dark trousers",(.045,.075,.12),.65)
black=material("Ant chitin",(.045,.025,.018),.25); amber=material("Ant abdomen",(.17,.07,.025),.28); glass=material("Jar glass",(.5,.85,.9),.15,0,em=(.12,.35,.4),es=.22)
yog=material("Yogurt",(.95,.92,.78),.3); cloth=material("Cloth",(.8,.83,.76),.85); wood=material("Bench",(.23,.13,.07),.4)
# seamless studio set and bench
cube("Cyclorama floor",(0,0,-.15),(16,16,.3),blue2,.1)
cube("Lab workbench",(0,0,1.0),(6.4,2.0,.22),wood,.12)
for x in (-2.8,2.8):
 for y in (-.75,.75): cube("Workbench leg",(x,y,.48),(.16,.16,1.0),wood,.04)
# jar group, center at bench
jarroot=bpy.data.objects.new("Glass jar root",None); S.collection.objects.link(jarroot); jarroot.location=(-.65,0,1.13)
jar=cylinder("Clear glass jar", (-.65,0,1.61),.52,.95,glass); jar.parent=jarroot; jar.matrix_parent_inverse=jarroot.matrix_world.inverted()
# rim + contents + cloth
rim=cylinder("Jar rim",(-.65,0,2.11),.55,.09,glass); rim.parent=jarroot; rim.matrix_parent_inverse=jarroot.matrix_world.inverted()
contents=cylinder("Yogurt in jar",(-.65,0,1.40),.45,.48,yog); contents.parent=jarroot; contents.matrix_parent_inverse=jarroot.matrix_world.inverted()
lid=cylinder("Jar lid",(-.65,0,2.21),.54,.12,cloth); lid.parent=jarroot; lid.matrix_parent_inverse=jarroot.matrix_world.inverted()
clothpiece=sphere("Folded cloth",(-.65,0,2.33),(.66,.58,.12),cloth); clothpiece.parent=jarroot; clothpiece.matrix_parent_inverse=jarroot.matrix_world.inverted()
# researcher stylized articulated figure at right, root controls body
root=bpy.data.objects.new("Researcher root",None); S.collection.objects.link(root); root.location=(1.65,-.15,1.1)
torso=cube("Coat torso",(1.65,-.15,1.95),(.7,.42,.95),coat,.12)
head=sphere("Head",(1.65,-.16,2.62),(.34,.31,.38),skin)
hair=sphere("Hair cap",(1.65,-.16,2.85),(.35,.32,.18),black)
for ob in (torso,head,hair): ob.parent=root; ob.matrix_parent_inverse=root.matrix_world.inverted()
# face features
for x in (1.52,1.78): sphere("Eye",(x,-.455,2.66),(.045,.025,.05),black)
sphere("Nose",(1.65,-.48,2.56),(.055,.045,.07),skin)
# legs, articulated pivots
legs=[]
for side in (-1,1):
 hip=bpy.data.objects.new("Leg pivot",None); S.collection.objects.link(hip); hip.location=(1.65+side*.19,-.15,1.55); hip.parent=root; hip.matrix_parent_inverse=root.matrix_world.inverted()
 leg=cube("Trouser leg",(1.65+side*.19,-.15,1.2),(.19,.24,.72),pants,.06); leg.parent=hip; leg.matrix_parent_inverse=hip.matrix_world.inverted()
 foot=sphere("Shoe",(1.65+side*.19,-.25,.86),(.16,.28,.11),black); foot.parent=hip; foot.matrix_parent_inverse=hip.matrix_world.inverted(); legs.append(hip)
# arm pivots + forearms + hands
arms=[]
for side in (-1,1):
 pivot=bpy.data.objects.new("Arm pivot",None); S.collection.objects.link(pivot); pivot.location=(1.65+side*.38,-.15,2.25); pivot.parent=root; pivot.matrix_parent_inverse=root.matrix_world.inverted()
 upper=cube("Coat sleeve",(1.65+side*.48,-.2,1.95),(.2,.25,.62),coat,.07); upper.parent=pivot; upper.matrix_parent_inverse=pivot.matrix_world.inverted()
 hand=sphere("Hand",(1.65+side*.48,-.25,1.64),(.13,.12,.13),skin); hand.parent=pivot; hand.matrix_parent_inverse=pivot.matrix_world.inverted(); arms.append(pivot)
# ant nest mound + dirt
nest=sphere("Ant nest mound",(-.65,.65,1.18),(.72,.52,.26),material("Nest soil",(.18,.09,.035),.95))
for i in range(7):
 x=-.65+math.cos(i*2.4)*(.18+.045*i); y=.65+math.sin(i*2.4)*(.16+.025*i)
 sphere("Nest entrance",(x,y,1.39),(.055,.05,.012),black)
# ants each as body, head, abdomen, six legs and antenna; grouped parent
ants=[]
for i in range(12):
 aroot=bpy.data.objects.new("Ant %02d"%i,None); S.collection.objects.link(aroot)
 angle=i*2.399; rad=.2+(i%4)*.09; x=-.65+math.cos(angle)*rad; y=.65+math.sin(angle)*rad
 aroot.location=(x,y,1.43); ants.append(aroot)
 parts=[sphere("Ant thorax",(x,y,1.43),(.07,.06,.06),black),
 sphere("Ant head",(x+.09,y,1.44),(.075,.065,.065),black),
 sphere("Ant abdomen",(x-.13,y,1.43),(.12,.085,.08),amber)]
 for j in range(3):
  for side in (-1,1):
   leg=cylinder("Ant leg",(x+(j-1)*.045,y+side*.095,1.405),.012,.19,black,8); leg.rotation_euler[0]=side*.65; parts.append(leg)
 for p in parts: p.parent=aroot; p.matrix_parent_inverse=aroot.matrix_world.inverted()
# yogurt spoon prop
spoon=cylinder("Spoon handle",(0,0,0),.025,.52,material("Spoon metal",(.65,.72,.78),.2,.8),16); spoon.location=(1.2,-.2,1.25); spoon.rotation_euler[1]=math.radians(65)
bowl=sphere("Spoon bowl",(1.2,-.2,1.52),(.11,.06,.035),material("Spoon bowl metal",(.7,.78,.84),.18,.85))
# light rig
world=bpy.data.worlds.new("Soft blue studio"); world.use_nodes=True; world.node_tree.nodes["Background"].inputs["Color"].default_value=(.025,.09,.14,1); world.node_tree.nodes["Background"].inputs["Strength"].default_value=.45; S.world=world
def area(name,loc,target,power,size,color):
 d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.shape="DISK"; d.size=size; d.color=color; o=bpy.data.objects.new(name,d); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
area("Key softbox",(1,-5,6),(0,0,1.5),850,5,(.72,.88,1)); area("Warm rim",(-4,2,4),(0,0,1.5),1100,3,(1,.55,.28)); area("Fill",(4,3,4),(1,0,1.5),700,4,(.3,.8,1))
# walk-in + body reaction and reaching; animated pivots
for fr,loc in [(1,(2.55,-.15,1.1)),(80,(2.55,-.15,1.1)),(125,(1.65,-.15,1.1)),(END,(1.65,-.15,1.1))]: key(root,fr,loc=loc)
for i,hip in enumerate(legs):
 for fr,ang in [(80,0),(95,(-1 if i==0 else 1)*.45),(110,0),(125,0)]: key(hip,fr,rot=(ang,0,0))
# reach jar, remove cover, inspect, retrieve, taste
for i,arm in enumerate(arms):
 side=-1 if i==0 else 1
 seq=[(1,0),(150,0),(180,side*.3),(205,side*.72),(250,side*.72),(280,side*.15),(400,side*.15),(455,side*.55),(500,side*.8),(560,side*.35),(END,side*.08)]
 for fr,ang in seq: key(arm,fr,rot=(ang,0,side*.12))
# jar moves to hand, cloth comes off, then jar lifted
for fr,loc in [(1,(-.65,0,1.13)),(205,(-.65,0,1.13)),(250,(-.25,-.25,1.35)),(300,(-.25,-.25,1.35)),(410,(-.65,0,1.13)),(455,(-.25,-.25,1.35)),(560,(-.25,-.25,1.35)),(END,(-.65,0,1.13))]: key(jarroot,fr,loc=loc)
for fr,loc,rot in [(1,(-.65,0,2.33),(0,0,0)),(205,(-.65,0,2.33),(0,0,0)),(230,(.0,-.1,2.65),(.4,.2,.8)),(300,(.0,-.1,2.65),(.4,.2,.8)),(410,(-.65,0,2.33),(0,0,0)),(END,(-.65,0,2.33),(0,0,0))]: key(clothpiece,fr,loc=loc,rot=rot)
# ants emerge and crawl toward jar; loop gait and subtle root travel
for i,a in enumerate(ants):
 start=320+i*3; base=a.location.copy()
 key(a,start,loc=base); key(a,start+60,loc=(base.x+.18,base.y-.22,base.z)); key(a,start+120,loc=(base.x+.34,base.y-.34,base.z))
# taste reaction: root/head slight recoil and jaw/head movement
for fr,ang in [(1,0),(500,0),(535,-.22),(560,.12),(590,0),(END,0)]: key(head,fr,rot=(0,ang,0))
# camera shot path with motivated push-ins and rack-like framing
shots=[
 (1,(0,-8,4.8),(0,0,1.35),34),
 (70,(-1.8,-5,3.1),(-.5,.1,1.45),42),
 (150,(2.7,-3.2,2.7),(1.4,-.1,2.0),52),
 (205,(-1.2,-2.4,2.4),(-.65,0,1.85),58),
 (275,(-.9,-1.6,1.95),(-.5,0,1.55),65),
 (330,(-.6,-1.25,1.8),(-.65,.65,1.43),72),
 (410,(2.4,-2.6,2.8),(1.2,-.2,1.9),52),
 (485,(1.2,-1.5,2.15),(.3,-.1,1.65),64),
 (560,(1.8,-1.2,2.0),(1.4,-.15,2.35),58),
 (650,(-.65,-1.0,1.75),(-.65,.65,1.45),78),
 (792,(0,-7,4.4),(0,0,1.4),36)]
for fr,loc,tgt,lens in shots:
 aim(cam,loc,tgt); cam.keyframe_insert("location",frame=fr); cam.keyframe_insert("rotation_euler",frame=fr); camdata.lens=lens; camdata.keyframe_insert("lens",frame=fr)
# smooth camera curves, object actions ease
for datab in [cam,camdata,root,jarroot,clothpiece,head]+legs+arms+ants:
 if datab.animation_data and datab.animation_data.action:
  for fc in datab.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation="BEZIER"; kp.handle_left_type="AUTO_CLAMPED"; kp.handle_right_type="AUTO_CLAMPED"
S.render.filepath="//frames/ant_yogurt_"
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILT ANT/YOGURT REFERENCE SHORT",OUT,"frames",END)
