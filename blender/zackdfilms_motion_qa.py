"""Blender 4.2-compatible humanoid rig and animation loop QA.

This is a read-only audit: it never edits actions, bones, weights or the .blend.
Usage: blender -b scene.blend -P zackdfilms_motion_qa.py -- --armature ZF_HeroHuman_Rigify_Control [--action Walk]
"""
import argparse
import json
import math
import sys
import bpy


def _side(name):
    n=name.lower()
    if ".l" in n or "left" in n: return "left"
    if ".r" in n or "right" in n: return "right"
    return ""


def audit_humanoid_rig(armature):
    if armature is None or armature.type != "ARMATURE":
        raise ValueError("Expected an ARMATURE object")
    names=[b.name for b in armature.data.bones]
    lower={}
    for side in ("left","right"):
        lower[side]={
            "thigh":any("thigh" in n.lower() and _side(n)==side for n in names),
            "shin":any(("shin" in n.lower() or "calf" in n.lower()) and _side(n)==side for n in names),
            "foot":any("foot" in n.lower() and _side(n)==side for n in names),
            "toe":any("toe" in n.lower() and _side(n)==side for n in names)
        }
    missing=[side+"_"+part for side,parts in lower.items() for part,ok in parts.items() if not ok and part!="toe"]
    return {
        "ok":not missing,
        "armature":armature.name,
        "bone_count":len(names),
        "lower_body":lower,
        "missing_required":missing,
        "toe_bones_present":all(lower[s]["toe"] for s in ("left","right")),
        "bone_names":names
    }


def _pose_snapshot(armature, frame):
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    return {pb.name:pb.matrix.copy() for pb in armature.pose.bones}


def _rotation_delta(a,b):
    return math.degrees(a.to_quaternion().rotation_difference(b.to_quaternion()).angle)


def _angular_velocity_vector(a,b):
    axis,angle=a.to_quaternion().rotation_difference(b.to_quaternion()).to_axis_angle()
    return axis * math.degrees(angle)


def audit_loop(armature, action=None, frames=None, tolerance_degrees=0.5, tolerance_meters=0.001):
    if armature.type!="ARMATURE":
        raise ValueError("Loop audit requires an armature")
    armature.animation_data_create()
    previous=armature.animation_data.action
    if action:
        if action not in bpy.data.actions: raise KeyError("Action not found: "+action)
        armature.animation_data.action=bpy.data.actions[action]
    act=armature.animation_data.action
    if act is None: raise ValueError("Armature has no active action")
    f0,f1=(int(frames[0]),int(frames[1])) if frames else (int(round(act.frame_range[0])),int(round(act.frame_range[1])))
    if f1-f0<4: raise ValueError("Loop audit needs at least five frames")
    scene=bpy.context.scene
    old_frame=scene.frame_current
    try:
        p0=_pose_snapshot(armature,f0); p1=_pose_snapshot(armature,f1)
        p_before=_pose_snapshot(armature,f1-1); p_after=_pose_snapshot(armature,f0+1)
        pops=[]
        for name,a in p0.items():
            b=p1[name]
            rot=_rotation_delta(a,b)
            loc=(a.translation-b.translation).length
            if rot>tolerance_degrees or loc>tolerance_meters:
                pops.append({"bone":name,"rotation_delta_degrees":round(rot,4),"translation_delta_m":round(loc,6)})
        speed=[]; angular_speed=[]
        for name,a0 in p_before.items():
            a1=p1[name]; b0=p0[name]; b1=p_after[name]
            incoming=(a1.translation-a0.translation).length
            outgoing=(b1.translation-b0.translation).length
            if max(incoming,outgoing)>tolerance_meters and abs(incoming-outgoing)>tolerance_meters:
                speed.append({"bone":name,"incoming_m_per_frame":round(incoming,6),"outgoing_m_per_frame":round(outgoing,6)})
            in_omega=_angular_velocity_vector(a0,a1)
            out_omega=_angular_velocity_vector(b0,b1)
            delta=(in_omega-out_omega).length
            if delta>tolerance_degrees:
                angular_speed.append({"bone":name,"incoming_degrees_per_frame":round(in_omega.length,4),
                                      "outgoing_degrees_per_frame":round(out_omega.length,4),
                                      "velocity_vector_delta_degrees":round(delta,4)})
        return {"ok":not pops and not speed and not angular_speed,"armature":armature.name,"action":act.name,"frames":[f0,f1],
                "pose_pops":pops[:30],"translation_speed_discontinuities":speed[:30],
                "angular_velocity_discontinuities":angular_speed[:30],
                "pose_pop_count":len(pops),"translation_speed_discontinuity_count":len(speed),
                "angular_velocity_discontinuity_count":len(angular_speed),
                "note":"Read-only loop seam audit; pose, translation velocity and angular velocity continuity are release gates. Review playback visually too."}
    finally:
        scene.frame_set(old_frame)
        armature.animation_data.action=previous


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--armature",required=True)
    p.add_argument("--action")
    p.add_argument("--frames",nargs=2,type=int)
    p.add_argument("--report")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    arm=bpy.data.objects.get(a.armature)
    if arm is None: raise KeyError("Armature not found: "+a.armature)
    report={"rig":audit_humanoid_rig(arm)}
    if a.action: report["loop"]=audit_loop(arm,a.action,a.frames)
    encoded=json.dumps(report,indent=2)
    if a.report:
        from pathlib import Path
        Path(a.report).parent.mkdir(parents=True,exist_ok=True)
        Path(a.report).write_text(encoded,encoding="utf-8")
    print(encoded)
    if not report["rig"]["ok"]: raise RuntimeError("Required humanoid lower-body bones missing")
    if "loop" in report and not report["loop"]["ok"]:
        raise RuntimeError("Animation loop seam QA failed: "+json.dumps(report["loop"]))


if __name__=="__main__":
    main()
