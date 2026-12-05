"""Small deterministic orchestrator with per-stage pass/fail boundaries."""
from __future__ import annotations
import json, os, traceback
from datetime import datetime, timezone
from . import geometry, materials, lighting, camera, rendering, qa
from .common import ensure_collection, safe_name

def run_pipeline(config):
    started = datetime.now(timezone.utc).isoformat()
    project = safe_name(config.get("project_name"), "ZF_Project")
    root = ensure_collection("ZF_" + project)
    report = {"project":project,"started_utc":started,"stages":[],"status":"running"}
    def stage(name, fn):
        try: report["stages"].append({"name":name,"status":"pass","result":fn()})
        except Exception as exc:
            report["stages"].append({"name":name,"status":"fail","error":str(exc),"traceback":traceback.format_exc()})
            raise
    try:
        material_specs = config.get("materials", [])
        material_map = {}
        def build_materials():
            for spec in material_specs:
                mat = materials.create_principled_material(spec)
                material_map[mat.name] = mat
            return sorted(material_map)
        stage("materials", build_materials)
        def build_geometry():
            env = config.get("environment", {})
            objects = geometry.create_environment_blockout(env, root)
            spec_by_name = {str(item.get("name")): item for item in env.get("boxes", []) + env.get("cylinders", [])}
            for obj in objects:
                spec = spec_by_name.get(obj.name, {})
                material_name = spec.get("material")
                if material_name:
                    if material_name not in material_map:
                        raise ValueError(f"Unknown material {material_name} on {obj.name}")
                    materials.assign_material(obj, material_map[material_name])
            return [obj.name for obj in objects]
        stage("environment_geometry", build_geometry)
        stage("lighting", lambda:[o.name for o in lighting.create_light_rig(config.get("lights",[]),root)])
        stage("world", lambda:lighting.configure_world(config.get("world",{})).name)
        stage("camera", lambda:camera.create_camera_path(config["camera"]) if config.get("camera") else None)
        stage("render_profile", lambda:rendering.configure_profile(config.get("render_profile","preview"),config.get("render",{})))
        stage("technical_qa", qa.inspect_scene)
        report["status"] = "pass" if report["stages"][-1]["result"]["status"] == "pass" else "fail"
    except Exception: report["status"] = "fail"
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    return report

def save_report(report, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path,"w",encoding="utf-8") as stream: json.dump(report,stream,indent=2)
    return path
