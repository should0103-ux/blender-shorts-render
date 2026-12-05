"""Provider-neutral Blender asset/scene production planning and validation.

This department creates a validated production handoff. It does not execute Blender
operators or modify existing .blend files.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping

AGENTS = (
    "asset_specification",
    "character_build_planner",
    "environment_prop_build_planner",
    "materials_lookdev_planner",
    "scene_assembly_validator",
)

@dataclass
class ProductionResult:
    status: str
    outputs: dict[str, dict[str, Any]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    handoff: dict[str, Any] = field(default_factory=dict)


def _load_instruction(name: str) -> str:
    path = Path(__file__).resolve().parent.parent / "agents" / f"{name}.md"
    prompt = path.read_text(encoding="utf-8")
    guide = path.parents[1] / "knowledge" / "multi_video_production_intelligence_2026-12-04.md"
    if guide.is_file():
        prompt += "\n\n" + guide.read_text(encoding="utf-8")
    deep = path.parents[1] / "knowledge" / "eight_video_deep_audit_addendum_2026-12-04.md"
    if deep.is_file():
        prompt += "\n\n" + deep.read_text(encoding="utf-8")
    blender_training = path.parents[1] / "knowledge" / "blender_production_workflow_intelligence_2026-12-05.md"
    if blender_training.is_file():
        prompt += "\n\n" + blender_training.read_text(encoding="utf-8")
    return prompt


def _parse(raw: str, agent: str) -> dict[str, Any]:
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{agent} returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{agent} output must be a JSON object")
    return value


def _unique_ids(items: list[dict[str, Any]], label: str, errors: list[str]) -> set[str]:
    found: set[str] = set()
    for item in items:
        ident = item.get("asset_id") or item.get("scene_id")
        if not isinstance(ident, str) or not ident.strip():
            errors.append(f"{label} contains an item without a stable ID")
            continue
        if ident in found:
            errors.append(f"{label} contains duplicate ID: {ident}")
        found.add(ident)
    return found


def validate_production_outputs(outputs: Mapping[str, dict[str, Any]], blueprint: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    spec = outputs.get("asset_specification", {})
    assets = spec.get("assets", [])
    if not isinstance(assets, list) or not assets:
        errors.append("asset_specification must contain a non-empty assets list")
        assets = []
    asset_ids = _unique_ids(assets, "assets", errors)

    for asset in assets:
        for dep in asset.get("dependencies", []):
            if dep not in asset_ids:
                errors.append(f"asset {asset.get('asset_id')} has unknown dependency {dep}")
        dims = asset.get("dimensions_m")
        if dims is not None and (not isinstance(dims, list) or len(dims) != 3 or any(not isinstance(v, (int, float)) or v <= 0 for v in dims)):
            errors.append(f"asset {asset.get('asset_id')} has invalid dimensions_m")

    for key, list_key in (("character_build_planner", "character_builds"), ("environment_prop_build_planner", "environment_builds")):
        data = outputs.get(key, {})
        rows = data.get(list_key, [])
        if not isinstance(rows, list):
            errors.append(f"{key}.{list_key} must be a list")
            continue
        for row in rows:
            if row.get("asset_id") not in asset_ids:
                errors.append(f"{key} references unknown asset {row.get('asset_id')}")

    env_data = outputs.get("environment_prop_build_planner", {})
    for row in env_data.get("prop_builds", []):
        if row.get("asset_id") not in asset_ids:
            errors.append(f"environment_prop_build_planner references unknown prop {row.get('asset_id')}")

    lookdev = outputs.get("materials_lookdev_planner", {}).get("lookdev", {})
    for mat in lookdev.get("material_specs", []):
        if mat.get("asset_id") not in asset_ids:
            errors.append(f"lookdev references unknown asset {mat.get('asset_id')}")

    scene_data = outputs.get("scene_assembly_validator", {})
    scenes = scene_data.get("scene_assemblies", [])
    if not isinstance(scenes, list) or not scenes:
        errors.append("scene_assembly_validator must contain scene_assemblies")
        scenes = []
    _unique_ids(scenes, "scene_assemblies", errors)
    approved_shots = {s.get("shot_id") for s in blueprint.get("shot_list", []) if isinstance(s, dict)}
    for scene in scenes:
        if not scene.get("shot_ids"):
            errors.append(f"scene {scene.get('scene_id')} has no shot_ids")
        for shot_id in scene.get("shot_ids", []):
            if approved_shots and shot_id not in approved_shots:
                errors.append(f"scene {scene.get('scene_id')} references unknown shot {shot_id}")
        for asset_id in scene.get("asset_ids", []):
            if asset_id not in asset_ids:
                errors.append(f"scene {scene.get('scene_id')} references unknown asset {asset_id}")
        frame_range = scene.get("frame_range")
        if not isinstance(frame_range, list) or len(frame_range) != 2 or not all(isinstance(v, int) for v in frame_range) or frame_range[1] < frame_range[0]:
            errors.append(f"scene {scene.get('scene_id')} has invalid frame_range")
        if not isinstance(scene.get("fps"), (int, float)) or scene.get("fps", 0) <= 0:
            errors.append(f"scene {scene.get('scene_id')} has invalid fps")
        resolution = scene.get("resolution")
        if not isinstance(resolution, list) or len(resolution) != 2 or any(not isinstance(v, int) or v <= 0 for v in resolution):
            errors.append(f"scene {scene.get('scene_id')} has invalid resolution")

    return errors


def run_production_department(
    approved_blueprint: Mapping[str, Any],
    agent_call: Callable[[str, str, dict[str, Any]], str],
    production_constraints: Mapping[str, Any] | None = None,
) -> ProductionResult:
    """Run five planning agents in sequence and return a validated human-review handoff."""
    if approved_blueprint.get("approval_status") != "approved":
        return ProductionResult(status="blocked", errors=["Approved pre-production blueprint is required"])
    if not approved_blueprint.get("shot_list") or not approved_blueprint.get("asset_inventory"):
        return ProductionResult(status="blocked", errors=["Blueprint must include shot_list and asset_inventory"])

    shared = {
        "approved_blueprint": dict(approved_blueprint),
        "production_constraints": dict(production_constraints or {}),
        "existing_blend_policy": "read-only; never overwrite or mutate existing project files",
    }
    outputs: dict[str, dict[str, Any]] = {}
    for name in AGENTS:
        payload = {**shared, "previous_outputs": outputs}
        try:
            outputs[name] = _parse(agent_call(name, _load_instruction(name), payload), name)
        except Exception as exc:
            return ProductionResult(status="needs_revision", outputs=outputs, errors=[str(exc)])

        if outputs[name].get("blockers"):
            return ProductionResult(status="blocked", outputs=outputs, errors=[f"{name} reported blockers"])

    errors = validate_production_outputs(outputs, approved_blueprint)
    if errors:
        return ProductionResult(status="needs_revision", outputs=outputs, errors=errors)

    handoff = {
        "department": "blender_asset_scene_production_v1",
        "status": "ready_for_human_approval",
        "execution_mode": "plan_only",
        "outputs": outputs,
        "approval_required_before_blender_execution": True,
        "existing_blend_files_mutated": False,
    }
    return ProductionResult(status="ready_for_human_approval", outputs=outputs, handoff=handoff)
