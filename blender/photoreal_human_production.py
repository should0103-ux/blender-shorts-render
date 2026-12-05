"""Detailed free photoreal-human assembly using MPFB2, CC0 system assets and Rigify.
Runs only in official Blender inside GitHub Actions. Never uses a metered generator.
"""
import bpy, os, sys, json, argparse, shutil, math, importlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

MPFB_COMMIT="d9648f3257a0b9712281d466245f30d656250154"
def cli():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--assets-root",required=True)
    p.add_argument("--render",required=True); p.add_argument("--face-render",required=True); p.add_argument("--foot-render",required=True); p.add_argument("--blend",required=True); p.add_argument("--report",required=True)
    return p.parse_args(av)

def dyn(mod_suffix,symbol):
    for name in list(sys.modules):
        if name.endswith(mod_suffix):
            mod=importlib.import_module(name)
            if hasattr(mod,symbol): return getattr(mod,symbol)
    raise RuntimeError("MPFB API unavailable: "+mod_suffix+"."+symbol)

def ensure_asset_root(asset_root):
    LocationService=dyn("mpfb.services.locationservice","LocationService")
    LocationService.ensure_relevant_directories_exist()
    target=Path(LocationService.get_user_data())
    source=Path(asset_root)
    copied={}
    for section in ("skins","eyes","eyebrows","eyelashes","teeth","tongue","hair","clothes","poses"):
        src=source/section
        if src.exists():
            dst=target/section
            shutil.copytree(src,dst,dirs_exist_ok=True)
            copied[section]=sum(1 for p in dst.rglob("*") if p.is_file())
    return str(target),copied

def principled_tune(material, roughness=None, subsurface=None):
    if not material or not material.use_nodes: return
    for node in material.node_tree.nodes:
        if node.type=="BSDF_PRINCIPLED":
            if roughness is not None: node.inputs["Roughness"].default_value=roughness
            if subsurface is not None and "Subsurface Weight" in node.inputs:
                node.inputs["Subsurface Weight"].default_value=subsurface

def make_fabric(name, base, rough=.68, sheen=.25, noise_scale=240):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nodes=nt.nodes; links=nt.links
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*base,1)
    bs.inputs["Roughness"].default_value=rough
    if "Sheen Weight" in bs.inputs: bs.inputs["Sheen Weight"].default_value=sheen
    if "Sheen Roughness" in bs.inputs: bs.inputs["Sheen Roughness"].default_value=.55
    noise=nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=noise_scale
    noise.inputs["Detail"].default_value=3.0; noise.inputs["Roughness"].default_value=.78
    bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.16; bump.inputs["Distance"].default_value=.0008
    links.new(noise.outputs["Fac"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return m

def add_area(name, location, target, energy, size, color):
    bpy.ops.object.light_add(type="AREA",location=location)
    o=bpy.context.object; o.name=name; o.data.energy=energy; o.data.shape="DISK"; o.data.size=size; o.data.color=color
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    return o

def make_sneaker_material(name, color, roughness):
    mat=bpy.data.materials.new(name); mat.diffuse_color=(*color,1); mat.use_nodes=True
    bs=mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=roughness
    if "Coat Weight" in bs.inputs: bs.inputs["Coat Weight"].default_value=.12
    return mat

def raise_trouser_hems(clothes_obj, body_world, height):
    """Raise only the lowest trouser vertices to expose the shoe upper and toe."""
    if not clothes_obj or clothes_obj.type!="MESH":
        raise RuntimeError("Required trousers mesh unavailable for footwear visibility fit")
    ground=min(v.z for v in body_world)
    # The proportional lift previously left the lowest cuff vertices near the
    # floor. Raise the ankle band decisively so the shoe upper and toe are not
    # occluded in the full-body camera.
    cutoff=ground+height*.20
    target_hem=ground+height*.135
    inv=clothes_obj.matrix_world.inverted()
    moved=0
    max_raise=0.0
    for vertex in clothes_obj.data.vertices:
        world=clothes_obj.matrix_world @ vertex.co
        if world.z<cutoff:
            weight=max(0.0,min(1.0,(cutoff-world.z)/max(cutoff-ground,1e-6)))
            new_z=world.z+(target_hem-world.z)*weight
            max_raise=max(max_raise,new_z-world.z)
            world.z=new_z
            vertex.co=inv @ world
            moved+=1
    clothes_obj.data.update()
    if moved<10: raise RuntimeError("Trouser hem adjustment found too few lower-leg vertices")
    return {"moved_vertices":moved,"max_raise_m":round(max_raise,4),"cutoff_height_m":round(cutoff-ground,4),"target_hem_height_m":round(target_hem-ground,4)}


def add_custom_sneakers(body_world, center, height, rig):
    """Add visible, paired low-profile shoes around the actual foot geometry.

    MPFB's shoe asset remains in the scene as a source garment, but this fitted
    procedural pair guarantees that the final full-body render has readable
    shoe silhouettes, soles and laces rather than relying on a filename check.
    """
    zmin=min(v.z for v in body_world); threshold=zmin+height*.06
    sole_mat=make_sneaker_material("ZF_Sneaker_Rubber_Sole",(.24,.26,.29),.72)
    upper_mat=make_sneaker_material("ZF_Sneaker_Leather_Textile",(.025,.045,.075),.42)
    lace_mat=make_sneaker_material("ZF_Sneaker_Laces",(.72,.74,.76),.62)
    created=[]; foot_parent_bones={}
    for side, predicate in (("Left",lambda v:v.x<center.x),("Right",lambda v:v.x>=center.x)):
        suffix=".L" if side=="Left" else ".R"
        candidates=[b.name for b in rig.data.bones if "foot" in b.name.lower() and b.name.endswith(suffix)]
        bone_name=next((n for n in candidates if n.startswith("DEF-")),None) or next((n for n in candidates if not n.startswith(("ORG-","MCH-"))),None)
        if not bone_name: raise RuntimeError("No deform/control foot bone available to fit "+side+" sneaker")
        bpy.context.view_layer.update()
        bone_world=rig.matrix_world @ rig.pose.bones[bone_name].matrix
        foot_x=bone_world.translation.x
        # Restrict fitting to vertices around the actual foot control. The prior
        # half-body split included lower-shin vertices and pushed shoes too far apart.
        radius=max(height*.085,.095)
        pts=[v for v in body_world if v.z<=threshold and abs(v.x-foot_x)<=radius]
        if len(pts)<10: raise RuntimeError("Cannot fit "+side+" sneaker: foot-local vertices missing")
        xmin=min(v.x for v in pts); xmax=max(v.x for v in pts)
        ymin=min(v.y for v in pts); ymax=max(v.y for v in pts)
        foot_low=min(v.z for v in pts)
        width=max(min(xmax-xmin,.13),.085)*1.08
        length=max(min(ymax-ymin,.28),.18)*1.12
        x=foot_x
        # Keep the toe only slightly forward of the foot's measured center.
        y=(ymin+ymax)*.5-length*.08
        sole_h=max(height*.026,.026); upper_h=max(height*.095,.095)
        sole_bottom=foot_low+.004
        # Rubber outsole with rounded perimeter and a small raised heel.
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,sole_bottom+sole_h*.5))
        sole=bpy.context.object; sole.name="ZF_Custom_Sneaker_"+side+"_Sole"
        sole.dimensions=(width,length,sole_h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=sole.modifiers.new("Rounded_Rubber_Edge","BEVEL"); bevel.width=min(sole_h*.32,width*.08,length*.08); bevel.segments=4
        sole.modifiers.new("Sole_Weighted_Normals","WEIGHTED_NORMAL"); sole.data.materials.append(sole_mat)
        # Rounded upper volume, slightly inset from the outsole.
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=(x,y,sole_bottom+sole_h*.48+upper_h*.50))
        upper=bpy.context.object; upper.name="ZF_Custom_Sneaker_"+side+"_Upper"
        upper.scale=(width*.50,length*.50,upper_h*.58); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for poly in upper.data.polygons: poly.use_smooth=True
        upper.data.materials.append(upper_mat)
        # A forward toe cap breaks clear of the trouser cuff in the frontal camera.
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,location=(x,y-length*.34,sole_bottom+sole_h*.5+upper_h*.38))
        toe=bpy.context.object; toe.name="ZF_Custom_Sneaker_"+side+"_Toe"
        toe.scale=(width*.46,length*.30,upper_h*.42); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        for poly in toe.data.polygons: poly.use_smooth=True
        toe.data.materials.append(upper_mat)
        # Tongue and three transverse laces sit on the top surface.
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y+length*.08,sole_bottom+sole_h*.5+upper_h*.78))
        tongue=bpy.context.object; tongue.name="ZF_Custom_Sneaker_"+side+"_Tongue"
        tongue.dimensions=(width*.25,length*.27,upper_h*.10); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        bevel=tongue.modifiers.new("Tongue_Soft_Edges","BEVEL"); bevel.width=min(upper_h*.035,width*.03); bevel.segments=3
        tongue.data.materials.append(upper_mat)
        for i,offset in enumerate((-.12,0,.12),start=1):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y+length*offset,sole_bottom+sole_h*.5+upper_h*.83))
            lace=bpy.context.object; lace.name="ZF_Custom_Sneaker_"+side+"_Lace_"+str(i)
            lace.dimensions=(width*.40,length*.026,upper_h*.045); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
            bevel=lace.modifiers.new("Lace_Roundover","BEVEL"); bevel.width=min(upper_h*.012,length*.01); bevel.segments=2
            lace.data.materials.append(lace_mat)
        side_objects=[sole,upper,toe,tongue]
        side_objects.extend([bpy.data.objects["ZF_Custom_Sneaker_"+side+"_Lace_"+str(i)] for i in (1,2,3)])
        for obj in side_objects:
            # Child Of with an explicit inverse preserves the fitted world pose
            # while keeping the shoe attached to the corresponding Rigify foot.
            bpy.context.view_layer.update()
            bone_world=rig.matrix_world @ rig.pose.bones[bone_name].matrix
            follow=obj.constraints.new("CHILD_OF")
            follow.name="ZF_Shoe_Follow_Foot"
            follow.target=rig; follow.subtarget=bone_name
            follow.inverse_matrix=bone_world.inverted() @ obj.matrix_world
        foot_parent_bones[side]=bone_name
        created.extend([obj.name for obj in side_objects])
    return {"objects":created,"foot_parent_bones":foot_parent_bones}


def add_skin_microdetail(material):
    if not material or not material.use_nodes: return
    nodes=material.node_tree.nodes; links=material.node_tree.links
    bs=next((n for n in nodes if n.type=="BSDF_PRINCIPLED"),None)
    if bs is None: return
    noise=nodes.new("ShaderNodeTexNoise"); noise.name="ZF_Skin_Microtexture_Noise"
    noise.inputs["Scale"].default_value=320.0; noise.inputs["Detail"].default_value=2.0
    noise.inputs["Roughness"].default_value=.72
    bump=nodes.new("ShaderNodeBump"); bump.name="ZF_Skin_Microtexture_Bump"
    bump.inputs["Strength"].default_value=.055; bump.inputs["Distance"].default_value=.00012
    existing=bs.inputs["Normal"].links[0].from_socket if bs.inputs["Normal"].is_linked else None
    if existing: links.new(existing,bump.inputs["Normal"])
    links.new(noise.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],bs.inputs["Normal"])

def main():
    a=cli()
    # Fresh CI scene; this file is generated in a disposable runner, never overwrites user .blend.
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.name!="Collection": bpy.data.collections.remove(c)
    if bpy.app.version < (4,2,0): raise RuntimeError("MPFB2 needs Blender 4.2+")
    bpy.ops.preferences.addon_enable(module="rigify")
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    HumanService=dyn("mpfb.services.humanservice","HumanService")
    AssetService=dyn("mpfb.services.assetservice","AssetService")
    TargetService=dyn("mpfb.services.targetservice","TargetService")
    HumanProps=dyn("mpfb.entities.objectproperties","HumanObjectProperties")
    RigService=dyn("mpfb.services.rigservice","RigService")
    SystemService=dyn("mpfb.services.systemservice","SystemService")
    if not SystemService.check_for_rigify(): raise RuntimeError("Rigify unavailable")
    user_data,asset_counts=ensure_asset_root(a.assets_root)
    # Build a fictional adult male phenotype with measured, non-stylized proportions.
    basemesh=HumanService.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1)
    HumanProps.set_value("gender",0.0,entity_reference=basemesh)
    HumanProps.set_value("asian",.65,entity_reference=basemesh)
    HumanProps.set_value("african",0.0,entity_reference=basemesh)
    HumanProps.set_value("caucasian",.35,entity_reference=basemesh)
    TargetService.reapply_macro_details(basemesh)
    basemesh.name="ZF_HeroHuman_Basemesh"
    # Apply bundled CC0 skin through MPFB's enhanced SSS material system.
    skin_path=AssetService.find_asset_absolute_path("young_asian_male.mhmat",asset_subdir="skins")
    if not skin_path: raise RuntimeError("CC0 skin asset missing: young_asian_male.mhmat")
    HumanService.set_character_skin(skin_path,basemesh,skin_type="ENHANCED_SSS",material_instances=True)
    # Attach correctly fitted MPFB Rigify metarig and generate production control rig.
    metarig=HumanService.add_builtin_rig(basemesh,"rigify.human_toes",import_weights=True)
    rig=RigService.generate_rigify_rig(metarig,meta_rig_action="delete")
    if not rig or rig.type!="ARMATURE": raise RuntimeError("Rigify control rig generation failed")
    rig.name="ZF_HeroHuman_Rigify_Control"
    # Verify both complete legs and feet exist in the generated rig before wardrobe.
    rig_bone_names=[b.name for b in rig.data.bones]
    lower_bones={
      "left_thigh":any("thigh" in n.lower() and (".l" in n.lower() or "left" in n.lower()) for n in rig_bone_names),
      "right_thigh":any("thigh" in n.lower() and (".r" in n.lower() or "right" in n.lower()) for n in rig_bone_names),
      "left_shin":any(("shin" in n.lower() or "calf" in n.lower()) and (".l" in n.lower() or "left" in n.lower()) for n in rig_bone_names),
      "right_shin":any(("shin" in n.lower() or "calf" in n.lower()) and (".r" in n.lower() or "right" in n.lower()) for n in rig_bone_names),
      "left_foot":any("foot" in n.lower() and (".l" in n.lower() or "left" in n.lower()) for n in rig_bone_names),
      "right_foot":any("foot" in n.lower() and (".r" in n.lower() or "right" in n.lower()) for n in rig_bone_names),
      "left_toe":any("toe" in n.lower() and (".l" in n.lower() or "left" in n.lower()) for n in rig_bone_names),
      "right_toe":any("toe" in n.lower() and (".r" in n.lower() or "right" in n.lower()) for n in rig_bone_names)
    }
    missing_lower=[k for k,v in lower_bones.items() if not v]
    if any(not lower_bones[k] for k in ("left_thigh","right_thigh","left_shin","right_shin","left_foot","right_foot")):
        raise RuntimeError("Full lower-body rig validation failed: "+", ".join(missing_lower))
    # Real MPFB body-part and clothing assets. AssetService resolves only from the verified CC0 pack.
    equip=[
      ("eyes","high-poly.mhclo","Eyes","MAKESKIN"),
      ("eyebrows","eyebrow001.mhclo","Eyebrows","MAKESKIN"),
      ("eyelashes","eyelashes01.mhclo","Eyelashes","MAKESKIN"),
      ("teeth","teeth_base.mhclo","Teeth","MAKESKIN"),
      ("hair","short02.mhclo","Hair","MAKESKIN"),
      ("clothes","male_casualsuit01.mhclo","Clothes","MAKESKIN"),
      ("clothes","shoes01.mhclo","Clothes","MAKESKIN")
    ]
    equipped=[]
    for subdir,filename,atype,mat_type in equip:
        path=AssetService.find_asset_absolute_path(filename,asset_subdir=subdir)
        if not path: raise RuntimeError("Required CC0 asset missing: "+subdir+"/"+filename)
        obj=HumanService.add_mhclo_asset(path,basemesh,asset_type=atype,subdiv_levels=1,material_type=mat_type,
          set_up_rigging=True,interpolate_weights=True,import_subrig=True,import_weights=True)
        if obj is None: raise RuntimeError("MPFB asset integration failed: "+filename)
        obj.name="ZF_"+atype+"_"+Path(filename).stem
        equipped.append({"file":filename,"type":atype,"vertices":len(obj.data.vertices) if obj.type=="MESH" else 0})
    # Compute the basemesh world bounds before using height/center in foot geometry checks.
    bpy.context.view_layer.update()
    early_corners=[basemesh.matrix_world @ Vector(c) for c in basemesh.bound_box]
    early_lo=min(v.z for v in early_corners); early_hi=max(v.z for v in early_corners)
    height=early_hi-early_lo
    center=sum(early_corners,Vector())/8
    # Verify actual mesh geometry exists at both feet, not merely foot bones or a footwear filename.
    body_world=[basemesh.matrix_world @ v.co for v in basemesh.data.vertices]
    trouser_hem_adjustment=raise_trouser_hems(bpy.data.objects.get("ZF_Clothes_male_casualsuit01"),body_world,height)
    custom_shoes=add_custom_sneakers(body_world,center,height,rig)
    body_foot_z=min(v.z for v in body_world)+height*.06
    body_left=sum(1 for v in body_world if v.z<=body_foot_z and v.x<center.x)
    body_right=sum(1 for v in body_world if v.z<=body_foot_z and v.x>=center.x)
    shoe_objects=[o for o in bpy.context.scene.objects if o.type=="MESH" and ("shoe" in o.name.lower())]
    shoe_world=[o.matrix_world @ v.co for o in shoe_objects for v in o.data.vertices]
    shoe_left=shoe_right=0
    if shoe_world:
        shoe_mid=(min(v.x for v in shoe_world)+max(v.x for v in shoe_world))*.5
        shoe_z=min(v.z for v in shoe_world)+.04
        shoe_left=sum(1 for v in shoe_world if v.z<=shoe_z and v.x<shoe_mid)
        shoe_right=sum(1 for v in shoe_world if v.z<=shoe_z and v.x>=shoe_mid)
    feet_geometry={"body_left_foot_vertices":body_left,"body_right_foot_vertices":body_right,
      "shoe_left_foot_vertices":shoe_left,"shoe_right_foot_vertices":shoe_right,
      "body_feet_geometry_present":body_left>10 and body_right>10,
      "paired_shoe_geometry_present":shoe_left>3 and shoe_right>3}
    if not feet_geometry["body_feet_geometry_present"] or not feet_geometry["paired_shoe_geometry_present"]:
        raise RuntimeError("Full-body foot geometry validation failed: "+json.dumps(feet_geometry))
    # Improve physical response of fabric assets without replacing MPFB's fitted topology/material slots.
    for obj in bpy.data.objects:
        if obj.type=="MESH" and any(k in obj.name.lower() for k in ("clothes","shoes")):
            for slot in obj.material_slots:
                principled_tune(slot.material,roughness=.58)
    # Preserve MPFB enhanced skin group and subtly tune any exposed Principled layers.
    for slot in basemesh.material_slots:
        principled_tune(slot.material,roughness=.43,subsurface=.07)
        add_skin_microdetail(slot.material)
    # A controlled neutral studio world and a full-body portrait composition.
    scene=bpy.context.scene
    if scene.world is None: scene.world=bpy.data.worlds.new("ZF_Cinematic_Studio_World")
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(.035,.045,.065,1); bg.inputs["Strength"].default_value=.28
    bpy.context.view_layer.update()
    corners=[basemesh.matrix_world @ Vector(c) for c in basemesh.bound_box]
    lo=min(v.z for v in corners); hi=max(v.z for v in corners); height=hi-lo
    center=sum(corners,Vector())/8
    # Seamless cyclorama: floor rolls into a curved wall so no hard horizon line crosses the portrait.
    cyc_mat=make_fabric("ZF_Studio_Cyclorama_Matte",(.055,.065,.082),.88,.0,120)
    profile=[]
    floor_z=lo-.012
    for yy in (-100,-40,-10,4,8): profile.append((yy,floor_z))
    radius=8.0
    for step in range(1,13):
        ang=(math.pi*.5)*step/12
        profile.append((8+radius*math.sin(ang),floor_z+radius*(1-math.cos(ang))))
    profile.extend([(16,floor_z+radius+12),(16,floor_z+radius+40)])
    verts=[]
    for xx in (-100,100):
        for yy,zz in profile: verts.append((xx,yy,zz))
    n=len(profile); faces=[]
    for j in range(n-1): faces.append((j,j+1,n+j+1,n+j))
    mesh=bpy.data.meshes.new("ZF_Cyclorama_Mesh"); mesh.from_pydata(verts,[],faces); mesh.materials.append(cyc_mat); mesh.update()
    cyc=bpy.data.objects.new("ZF_Studio_Cyclorama",mesh); scene.collection.objects.link(cyc)
    for poly in mesh.polygons: poly.use_smooth=True
    # Set the final portrait aspect before solving camera framing.
    scene.render.resolution_x=1024; scene.render.resolution_y=1536; scene.render.resolution_percentage=100
    # Solve full-body framing from every character mesh bound rather than guessing a camera distance.
    character_meshes=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.name!="ZF_Studio_Cyclorama" and not o.name.startswith("WGT-") and not o.hide_render]
    character_corners=[o.matrix_world @ Vector(corner) for o in character_meshes for corner in o.bound_box]
    view_dir=Vector((.22,-1.0,.10)).normalized()
    bpy.ops.object.camera_add(location=center+view_dir*max(height*3.8,4.5))
    cam=bpy.context.object; cam.name="ZF_Hero_FullBody_Camera"
    cam.data.lens=55; cam.data.sensor_fit="AUTO"
    cam.data.dof.use_dof=True; cam.data.dof.focus_object=basemesh; cam.data.dof.aperture_fstop=8.0
    scene.camera=cam
    distance=max(height*3.8,4.5)
    for _ in range(30):
        cam.location=center+view_dir*distance
        cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler()
        bpy.context.view_layer.update()
        projected=[world_to_camera_view(scene,cam,p) for p in character_corners]
        if all(p.z>0 and .07<=p.x<=.93 and .06<=p.y<=.94 for p in projected): break
        distance*=1.12
    else: raise RuntimeError("Full-body camera could not frame all character geometry")
    add_area("ZF_Key_Softbox",(2.8,-3.2,hi+1.0),center,560,3.0,(1.0,.86,.76))
    add_area("ZF_Fill_Softbox",(-3.0,-2.0,center.z+.45),center,240,4.0,(.76,.84,1.0))
    add_area("ZF_Rim_Strip",(0.5,2.6,hi+.35),center,650,2.0,(.82,.88,1.0))
    add_area("ZF_Front_EyeLight",(0,-3.8,center.z+.65),center,110,1.2,(1.0,.92,.82))
    # High-quality but CPU-budget-aware preview; final quality can be raised after visual sign-off.
    scene.render.engine="CYCLES"; scene.cycles.samples=64; scene.cycles.use_denoising=True
    scene.cycles.preview_samples=16
    scene.render.resolution_x=1024; scene.render.resolution_y=1536; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.image_settings.color_mode="RGBA"
    scene.render.filepath=os.path.abspath(a.render)
    scene.view_settings.view_transform="AgX"
    scene.render.image_settings.compression=15
    scene.frame_start=1; scene.frame_end=48; scene.frame_set(1)
    # A restrained breathing/idle test on a torso control if the generated rig exposes one.
    rig.animation_data_create()
    action=bpy.data.actions.new("ZF_HeroHuman_Breathing_Idle_QA"); rig.animation_data.action=action
    torso=next((pb for pb in rig.pose.bones if "spine" in pb.name.lower() and "ik" not in pb.name.lower()),None)
    if torso:
        torso.rotation_mode="XYZ"
        for frame,value in ((1,0.0),(13,.012),(25,0.0),(37,-.012),(49,0.0)):
            scene.frame_set(frame); torso.rotation_euler[1]=value
            torso.keyframe_insert(data_path="rotation_euler",frame=frame,group="Breathing_Idle")
        for fc in action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    scene.frame_set(1)
    os.makedirs(os.path.dirname(os.path.abspath(a.blend)),exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.render)),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    bpy.ops.render.render(write_still=True)
    # Separate face close-up QA render: inspect skin response, eyes, brows, lashes and hairline.
    face_target=Vector((center.x,center.y,hi-height*.115))
    face_dir=Vector((.10,-1.0,.015)).normalized()
    bpy.ops.object.camera_add(location=face_target+face_dir*1.15)
    face_cam=bpy.context.object; face_cam.name="ZF_Hero_Face_Closeup_Camera"
    face_cam.data.lens=85; face_cam.data.sensor_fit="AUTO"
    face_cam.rotation_euler=(face_target-face_cam.location).to_track_quat("-Z","Y").to_euler()
    face_cam.data.dof.use_dof=True; face_cam.data.dof.focus_distance=1.15; face_cam.data.dof.aperture_fstop=8.0
    scene.camera=face_cam
    scene.render.resolution_x=768; scene.render.resolution_y=1024; scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath(a.face_render)
    os.makedirs(os.path.dirname(os.path.abspath(a.face_render)),exist_ok=True)
    bpy.ops.render.render(write_still=True)
    # Independent shoe visibility audit and foot close-up render.
    shoe_visibility={}
    depsgraph=bpy.context.evaluated_depsgraph_get()
    for side in ("Left","Right"):
        toe_obj=bpy.data.objects.get("ZF_Custom_Sneaker_"+side+"_Toe")
        upper_obj=bpy.data.objects.get("ZF_Custom_Sneaker_"+side+"_Upper")
        targets=[o.matrix_world.translation.copy() for o in (toe_obj,upper_obj) if o]
        hits=[]; hit_names=[]; target_points=[]
        for target in targets:
            target_points.append([round(v,5) for v in target])
            direction=(target-cam.location).normalized()
            hit,loc,normal,face_index,hit_obj,matrix=scene.ray_cast(depsgraph,cam.location,direction)
            hits.append(bool(hit and hit_obj and ("sneaker" in hit_obj.name.lower() or "shoe" in hit_obj.name.lower())))
            hit_names.append(hit_obj.name if hit and hit_obj else None)
        shoe_visibility[side]={"visible":any(hits),"sample_hits":hits,"first_hit_objects":hit_names,"target_world":target_points}
    shoe_objs=[o for o in character_meshes if "sneaker" in o.name.lower()]
    shoe_corners=[o.matrix_world @ Vector(corner) for o in shoe_objs for corner in o.bound_box]
    shoe_center=sum(shoe_corners,Vector())/len(shoe_corners)
    foot_cam_dir=Vector((.35,-1.0,.20)).normalized()
    bpy.ops.object.camera_add(location=shoe_center+foot_cam_dir*.78)
    foot_cam=bpy.context.object; foot_cam.name="ZF_Hero_Footwear_Closeup_Camera"
    foot_cam.data.lens=70; foot_cam.data.sensor_fit="AUTO"
    foot_cam.rotation_euler=(shoe_center-foot_cam.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=foot_cam
    scene.render.resolution_x=640; scene.render.resolution_y=640; scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath(a.foot_render)
    os.makedirs(os.path.dirname(os.path.abspath(a.foot_render)),exist_ok=True)
    bpy.ops.render.render(write_still=True)
    scene.camera=cam
    scene.render.resolution_x=1024; scene.render.resolution_y=1536; scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath(a.render)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    report={
      "status":"pass","blender_version":bpy.app.version_string,"mpfb_version":"2.0.18","mpfb_commit":MPFB_COMMIT,
      "asset_license":"MakeHuman system assets CC0 per official asset pack index",
      "basemesh_vertices":len(basemesh.data.vertices),"basemesh_polygons":len(basemesh.data.polygons),
      "rig_bones":len(rig.data.bones),"rig_type":"MPFB Rigify generated control rig",
      "weighted_vertex_groups":len(basemesh.vertex_groups),"equipped_assets":equipped,
      "asset_counts":asset_counts,"animation_action":action.name,"render_bytes":os.path.getsize(a.render),
      "blend_bytes":os.path.getsize(a.blend),"face_render_bytes":os.path.getsize(a.face_render),"foot_render_bytes":os.path.getsize(a.foot_render),"bounds_height":round(height,4),
      "trouser_hem_adjustment":trouser_hem_adjustment,
      "custom_shoe_objects":custom_shoes["objects"],
      "custom_shoe_follow_bones":custom_shoes["foot_parent_bones"],
      "shoe_visibility_diagnostics":shoe_visibility,
      "full_body_validation":{"lower_body_bones":lower_bones,"missing_required_bones":missing_lower,
        "shoes_asset_present":any(x["file"]=="shoes01.mhclo" for x in equipped),
        "feet_geometry":feet_geometry,"shoe_visibility":shoe_visibility,
        "camera_framed_all_character_mesh_bounds":True,"camera_distance":round(distance,4),
        "character_meshes_in_frame":[o.name for o in character_meshes]},
      "rig_bone_names":rig_bone_names,
      "limitations":["preview is a first-pass MPFB hero asset, not final film VFX photorealism",
       "no hand-sculpted facial expression blendshape set","no bespoke quad retopology pass or wrinkle sculpt layers",
       "no close-up skin pore/eye specular review or animation deformation sweep","asset pack includes core CC0 assets; all non-core assets require separate licence review"]}
    if report["basemesh_vertices"]<10000 or report["rig_bones"]<100 or len(equipped)<7 or report["render_bytes"]<10000 or report["blend_bytes"]<10000 or report["face_render_bytes"]<10000 or report["foot_render_bytes"]<10000 or not all(v["visible"] for v in shoe_visibility.values()) or missing_lower or not report["full_body_validation"]["shoes_asset_present"] or not feet_geometry["body_feet_geometry_present"] or not feet_geometry["paired_shoe_geometry_present"]:
        report["status"]="fail"
    os.makedirs(os.path.dirname(os.path.abspath(a.report)),exist_ok=True)
    with open(a.report,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
    if report["status"]!="pass": raise RuntimeError("Photoreal human assembly QA failed")
if __name__=="__main__": main()
