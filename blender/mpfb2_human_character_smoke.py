"""Run the real MPFB2 human generator in official Blender headless CI.
MPFB2 code and its bundled CC0 basemesh are fetched from a pinned upstream commit.
"""
import bpy, os, sys, json, argparse, math
from mathutils import Vector


def args():
    av=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--render",required=True); p.add_argument("--blend",required=True); p.add_argument("--report",required=True)
    return p.parse_args(av)

def dynamic_import(suffix, symbol):
    import importlib
    for modname in list(sys.modules):
        if modname.endswith(suffix):
            mod=importlib.import_module(modname)
            if hasattr(mod,symbol): return getattr(mod,symbol)
    raise RuntimeError("MPFB module not found: "+suffix)

def main():
    a=args()
    # Remove factory-startup cube/camera/light so no default object contaminates the human preview.
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    if bpy.app.version < (4,2,0): raise RuntimeError("MPFB2 requires Blender 4.2+")
    # Enable the official bundled Rigify add-on as an available optional rig route.
    try: bpy.ops.preferences.addon_enable(module="rigify")
    except Exception as e: print("Rigify enable note:",e)
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    mpfb_version=dynamic_import("mpfb","VERSION")
    HumanService=dynamic_import("mpfb.services.humanservice","HumanService")
    RigService=dynamic_import("mpfb.services.rigservice","RigService")
    SystemService=dynamic_import("mpfb.services.systemservice","SystemService")
    if not SystemService.check_for_rigify(): raise RuntimeError("Blender Rigify add-on did not enable")
    basemesh=HumanService.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=0.1)
    if basemesh is None or basemesh.type!="MESH" or len(basemesh.data.vertices)<10000:
        raise RuntimeError("MPFB did not create the expected full human basemesh")
    basemesh.name="ZF_MPFB2_AdultHuman_BaseMesh"
    # Procedural skin lookdev: no paid textures, downloads, APIs or credits.
    skin=bpy.data.materials.new("ZF_Skin_Procedural_Free")
    skin.use_nodes=True
    nodes=skin.node_tree.nodes; links=skin.node_tree.links
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(0.48,0.29,0.21,1)
    bs.inputs["Roughness"].default_value=.42
    if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value=.075
    if "Subsurface Radius" in bs.inputs: bs.inputs["Subsurface Radius"].default_value=(1.0,.42,.22)
    tex=nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=185; tex.inputs["Detail"].default_value=2.0; tex.inputs["Roughness"].default_value=.7
    bump=nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.12; bump.inputs["Distance"].default_value=.012
    links.new(tex.outputs["Fac"],bump.inputs["Height"]); links.new(bump.outputs["Normal"],bs.inputs["Normal"])
    basemesh.data.materials.clear(); basemesh.data.materials.append(skin)
    # MPFB's own weighted standard humanoid rig, using its bundled CC0 weights.
    metarig=HumanService.add_builtin_rig(basemesh,"rigify.human_toes",import_weights=True)
    if metarig is None or metarig.type!="ARMATURE": raise RuntimeError("MPFB Rigify metarig was not created")
    rig=RigService.generate_rigify_rig(metarig,meta_rig_action="delete")
    if rig is None or rig.type!="ARMATURE": raise RuntimeError("Rigify control rig generation failed")
    rig.name="ZF_MPFB2_Rigify_Control_Rig"
    # A tiny proof-of-pipeline idle action. No claim of production-ready motion.
    rig.animation_data_create()
    action=bpy.data.actions.new("ZF_MPFB2_Idle_Smoke")
    rig.animation_data.action=action
    candidates=[b for b in rig.pose.bones if b.name.lower().startswith(("spine","upperarm","upper_arm"))]
    if not candidates: candidates=list(rig.pose.bones)[:3]
    for frame,angle in ((1,0.0),(13,.025),(25,0.0),(37,-.025),(49,0.0)):
        bpy.context.scene.frame_set(frame)
        for idx,pb in enumerate(candidates[:3]):
            pb.rotation_mode="XYZ"; pb.rotation_euler[1]=angle*(1 if idx%2==0 else -1)
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group="ZF_Idle")
    for fc in action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=48; scene.frame_set(1)
    # Studio environment
    # Neutral world background only; keep the floor out of the camera ray path
    # until the character's exact world-space placement is visually confirmed.
    if scene.world is None: scene.world=bpy.data.worlds.new("ZF_Studio_World")
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(.055,.065,.08,1)
    bg.inputs["Strength"].default_value=.35
    # Find evaluated bounds for reliable framing.
    bpy.context.view_layer.update()
    corners=[basemesh.matrix_world @ Vector(corner) for corner in basemesh.bound_box]
    center=sum(corners,Vector())/8
    height=max(v.z for v in corners)-min(v.z for v in corners)
    bpy.ops.object.camera_add(location=(2.1,-4.6,center.z+height*.62))
    cam=bpy.context.object; cam.name="ZF_MPFB_ThreeQuarter_Camera"
    cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=58; scene.camera=cam
    def light(name,loc,power,size,color):
        bpy.ops.object.light_add(type="AREA",location=loc); o=bpy.context.object; o.name=name
        o.data.energy=power; o.data.shape="DISK"; o.data.size=size; o.data.color=color
        o.rotation_euler=(center-o.location).to_track_quat("-Z","Y").to_euler()
    light("ZF_Key",(2,-3,center.z+height),650,3,(1,.83,.72))
    light("ZF_Fill",(-2,-2,center.z+.5),300,3,(.72,.82,1))
    light("ZF_Rim",(0,2,center.z+height),800,2,(1,.9,.8))
    scene.render.engine="CYCLES"; scene.cycles.samples=24; scene.cycles.use_denoising=True
    scene.render.resolution_x=512; scene.render.resolution_y=768; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.abspath(a.render)
    scene.view_settings.view_transform="AgX"
    os.makedirs(os.path.dirname(os.path.abspath(a.blend)),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    report={"status":"pass","blender_version":bpy.app.version_string,"mpfb_version":str(mpfb_version),
      "source_commit":"d9648f3257a0b9712281d466245f30d656250154","basemesh_vertices":len(basemesh.data.vertices),
      "basemesh_polygons":len(basemesh.data.polygons),"world_bounds_z":[round(min(v.z for v in corners),4),round(max(v.z for v in corners),4)],"rig_bones":len(rig.data.bones),"rig_type":"Rigify generated control rig",
      "weighted_vertex_groups":len(basemesh.vertex_groups),"animation_action":action.name,
      "render_bytes":os.path.getsize(a.render),"blend_bytes":os.path.getsize(a.blend),
      "limitations":["procedural skin shader only; no external skin/eye/hair/clothing packs","no close-up pore or grooming QA","idle is a runtime test, not final animation","Rigify control rig generated in CI; production deformation/animation QA still required"]}
    if report["basemesh_vertices"]<10000 or report["rig_bones"]<20 or report["render_bytes"]<1000 or report["blend_bytes"]<1000: report["status"]="fail"
    os.makedirs(os.path.dirname(os.path.abspath(a.report)),exist_ok=True)
    with open(a.report,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
    if report["status"]!="pass": raise RuntimeError("MPFB2 human validation failed")
if __name__=="__main__": main()
