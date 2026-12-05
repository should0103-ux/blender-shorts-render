"""Free procedural adult-human rig/render validation for official Blender in GitHub Actions.
This is an anatomy/rig pipeline smoke asset, not a photorealistic character claim.
"""
import bpy, math, json, os, sys
from mathutils import Vector

def cli():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--render",required=True); p.add_argument("--blend",required=True); p.add_argument("--report",required=True)
    return p.parse_args(argv)

def mat(name, color, rough=.55, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    s=m.node_tree.nodes.get("Principled BSDF"); s.inputs["Base Color"].default_value=(*color,1)
    s.inputs["Roughness"].default_value=rough; s.inputs["Metallic"].default_value=metallic
    return m

def sphere(name, loc, scale, material, collection):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    for c in list(o.users_collection): c.objects.unlink(o)
    collection.objects.link(o)
    return o

def cylinder_between(name, a, b, radius, material, collection):
    mid=(Vector(a)+Vector(b))/2; d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    o.data.materials.append(material); bevel=o.modifiers.new("Soft_edges","BEVEL"); bevel.width=.06; bevel.segments=3
    o.modifiers.new("Weighted_normals","WEIGHTED_NORMAL")
    for c in list(o.users_collection): c.objects.unlink(o)
    collection.objects.link(o); return o

def parent_bone(obj, arm, bone):
    world=obj.matrix_world.copy(); obj.parent=arm; obj.parent_type="BONE"; obj.parent_bone=bone; obj.matrix_world=world

def main():
    a=cli()
    # Dedicated smoke scene: no source .blend is opened or overwritten.
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name!="Collection": bpy.data.collections.remove(c)
    scene=bpy.context.scene
    assets=bpy.data.collections.new("ZF_Character_Assets"); scene.collection.children.link(assets)
    rigcol=bpy.data.collections.new("ZF_Character_Rig"); scene.collection.children.link(rigcol)
    skin=mat("Skin_warm_neutral",(0.48,.29,.20),.48)
    shirt=mat("Wardrobe_deep_teal",(.025,.16,.17),.72)
    trousers=mat("Wardrobe_charcoal",(.045,.055,.07),.78)
    shoes=mat("Shoes_dark_leather",(.025,.02,.018),.38)
    hair=mat("Hair_dark_brown",(.035,.018,.012),.72)
    white=mat("Eye_sclera",(.82,.78,.68),.25)
    iris=mat("Eye_iris",(.12,.055,.025),.28)
    ground=mat("Studio_floor",(.12,.14,.16),.82)
    # Basic skeleton in world-space height, with parent-bone attachment for body pieces.
    ad=bpy.data.armatures.new("ZF_Humanoid_Armature"); arm=bpy.data.objects.new("ZF_Humanoid_Rig",ad); rigcol.objects.link(arm)
    bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
    bones={}
    def bone(n,h,t,parent=None):
        b=ad.edit_bones.new(n); b.head=h; b.tail=t
        if parent: b.parent=ad.edit_bones[parent]
        bones[n]=1
    bone("root",(0,0,.05),(0,0,.95))
    bone("spine",(0,0,.95),(0,0,1.38),"root")
    bone("head",(0,0,1.38),(0,0,1.72),"spine")
    bone("upper_arm.L",(.22,0,1.31),(.48,0,1.08),"spine")
    bone("forearm.L",(.48,0,1.08),(.57,0,.82),"upper_arm.L")
    bone("upper_arm.R",(-.22,0,1.31),(-.48,0,1.08),"spine")
    bone("forearm.R",(-.48,0,1.08),(-.57,0,.82),"upper_arm.R")
    bone("thigh.L",(.12,0,.91),(.14,0,.52),"root")
    bone("shin.L",(.14,0,.52),(.14,0,.12),"thigh.L")
    bone("thigh.R",(-.12,0,.91),(-.14,0,.52),"root")
    bone("shin.R",(-.14,0,.52),(-.14,0,.12),"thigh.R")
    bpy.ops.object.mode_set(mode="OBJECT"); arm.show_in_front=True; ad.display_type="OCTAHEDRAL"
    # Core body forms
    parts=[]
    def part(n,loc,scale,ma,bn):
        o=sphere(n,loc,scale,ma,assets); parent_bone(o,arm,bn); parts.append(o); return o
    part("Pelvis",(0,0,.91),(.22,.13,.16),trousers,"root")
    part("Torso",(0,0,1.17),(.255,.145,.34),shirt,"spine")
    part("Neck",(0,0,1.43),(.075,.075,.12),skin,"head")
    part("Head",(0,-.005,1.59),(.145,.13,.19),skin,"head")
    part("Hair_cap",(0,.005,1.72),(.15,.135,.085),hair,"head")
    part("Ear_L",(.145,0,1.59),(.035,.045,.06),skin,"head")
    part("Ear_R",(-.145,0,1.59),(.035,.045,.06),skin,"head")
    part("Nose",(0,-.132,1.57),(.035,.05,.065),skin,"head")
    for x,side in ((.055,"L"),(-.055,"R")):
        part("Eye_white_"+side,(x,-.119,1.625),(.032,.018,.022),white,"head")
        part("Iris_"+side,(x,-.137,1.625),(.012,.008,.014),iris,"head")
    # Limbs: tapered cylinders plus joints, separately bone-parented for clear articulated structure.
    def limb(n,p1,p2,r,ma,bn):
        o=cylinder_between(n,p1,p2,r,ma,assets); parent_bone(o,arm,bn); parts.append(o)
        part(n+"_joint",p2,(r*1.05,r*1.05,r*1.05),skin,bn)
    limb("Upper_arm_L",(.25,0,1.31),(.48,0,1.08),.075,shirt,"upper_arm.L")
    limb("Forearm_L",(.48,0,1.08),(.57,0,.82),.055,skin,"forearm.L")
    limb("Upper_arm_R",(-.25,0,1.31),(-.48,0,1.08),.075,shirt,"upper_arm.R")
    limb("Forearm_R",(-.48,0,1.08),(-.57,0,.82),.055,skin,"forearm.R")
    limb("Thigh_L",(.12,0,.86),(.14,0,.52),.105,trousers,"thigh.L")
    limb("Shin_L",(.14,0,.52),(.14,0,.13),.065,trousers,"shin.L")
    limb("Thigh_R",(-.12,0,.86),(-.14,0,.52),.105,trousers,"thigh.R")
    limb("Shin_R",(-.14,0,.52),(-.14,0,.13),.065,trousers,"shin.R")
    for x,s in ((.14,"L"),(-.14,"R")):
        part("Shoe_"+s,(x,-.075,.065),(.09,.17,.065),shoes,"root")
        part("Hand_"+s,(x*4,-.01,.78),(.065,.045,.09),skin,"forearm."+s)
    # A short idle/walk-cycle test on the armature (rotation curves, not a production motion claim).
    scene.frame_start=1; scene.frame_end=48
    for f,ang in ((1,0),(13,.07),(25,0),(37,-.07),(49,0)):
        scene.frame_set(f)
        for name,sign in (("upper_arm.L",1),("upper_arm.R",-1)):
            pb=arm.pose.bones[name]; pb.rotation_mode="XYZ"; pb.rotation_euler[1]=ang*sign
            pb.keyframe_insert(data_path="rotation_euler",frame=f,group="ZF_Idle_Arms")
    if arm.animation_data and arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    # Studio ground, camera and soft lights.
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.015)); floor=bpy.context.object; floor.name="Studio_Floor"; floor.data.materials.append(ground)
    for c in list(floor.users_collection): c.objects.unlink(floor)
    assets.objects.link(floor)
    bpy.ops.object.camera_add(location=(2.5,-5.8,1.55)); cam=bpy.context.object; cam.name="Camera_Character_ThreeQuarter"
    cam.rotation_euler=(Vector((0,0,.92))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=58; scene.camera=cam
    def area(n,loc,power,size,color,target):
        bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=n; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color
        l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
    area("Key_Softbox",(2,-3,3.5),450,3.0,(1,.82,.68),(0,0,1))
    area("Fill_Softbox",(-2,-2,2),220,2.5,(.68,.8,1),(0,0,1))
    area("Rim_Softbox",(0,2,2.7),500,2.0,(1,.9,.78),(0,0,1))
    scene.render.engine="CYCLES"; scene.cycles.samples=16; scene.cycles.use_denoising=True
    scene.render.resolution_x=512; scene.render.resolution_y=768; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.abspath(a.render)
    scene.view_settings.view_transform="AgX"; scene.render.film_transparent=False
    scene.frame_set(1)
    os.makedirs(os.path.dirname(os.path.abspath(a.blend)),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    bpy.ops.render.render(write_still=True)
    # Save a second time after animation and render setup.
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    report={"status":"pass","blender_version":bpy.app.version_string,"character":"fictional_adult_human_procedural_rig_smoke",
            "rig_bones":len(ad.bones),"mesh_parts":len(parts),"animation_action":arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None,
            "frame_range":[scene.frame_start,scene.frame_end],"render_bytes":os.path.getsize(a.render),"blend_bytes":os.path.getsize(a.blend),
            "limitations":["procedural anatomy proxy, not photorealistic","no MPFB2 base mesh","no skin pore/roughness maps","no production weight-paint deformation QA"]}
    report["status"]="pass" if report["rig_bones"]>=10 and report["render_bytes"]>1000 and report["blend_bytes"]>1000 else "fail"
    os.makedirs(os.path.dirname(os.path.abspath(a.report)),exist_ok=True)
    with open(a.report,"w") as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
    if report["status"]!="pass": raise RuntimeError("Human rig smoke validation failed")

if __name__=="__main__": main()
