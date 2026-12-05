"""Headless Blender runtime smoke test for the Zackdfilms scene builder."""
from __future__ import annotations
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from zackdfilms_scene_builder import load_config, build, validate_scene

def args():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--config",required=True)
    p.add_argument("--render",required=True)
    p.add_argument("--blend",required=True)
    p.add_argument("--report",required=True)
    return p.parse_args(argv)

def main():
    a=args()
    cfg=load_config(a.config)
    cfg.setdefault("render",{})
    cfg["render"].update({"engine":"CYCLES","resolution_x":256,"resolution_y":455,
                          "resolution_percentage":100,"samples":8,"denoise":False})
    build_result=build(cfg)
    check=validate_scene(cfg)
    if check["status"]!="pass": raise RuntimeError("Scene validation failed: "+str(check))
    scene=bpy.context.scene
    scene.render.image_settings.file_format="PNG"
    scene.render.filepath=os.path.abspath(a.render)
    scene.render.resolution_percentage=100
    scene.cycles.samples=8
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(a.render) or os.path.getsize(a.render)<1000:
        raise RuntimeError("Render output missing or unexpectedly small")
    if not os.path.isfile(a.blend) or os.path.getsize(a.blend)<1000:
        raise RuntimeError("Saved .blend file missing or unexpectedly small")
    report={"status":"pass","blender_version":bpy.app.version_string,
            "build":build_result,"validation":check,"render":os.path.abspath(a.render),
            "render_bytes":os.path.getsize(a.render),"blend":os.path.abspath(a.blend),
            "blend_bytes":os.path.getsize(a.blend)}
    os.makedirs(os.path.dirname(os.path.abspath(a.report)),exist_ok=True)
    with open(a.report,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
