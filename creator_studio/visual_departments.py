"""Planning contracts for specialist visual-production agents.

These roles produce validated build plans for later Blender execution; the module
does not claim to run simulations, create VFX, or composite pixels itself.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

from creator_studio.agent_roster import get_agent

REQUIRED = {
    "ZF-27": ("retopology_plan",),
    "ZF-30": ("grooming_cloth_plan",),
    "ZF-33": ("vfx_cues",),
    "ZF-34": ("graphics_cues",),
    "ZF-35": ("lookdev_package",),
    "ZF-37": ("compositing_plan",),
}
AgentCall = Callable[[dict[str, Any], str, dict[str, Any]], Mapping[str, Any]]


@dataclass
class VisualDepartmentRun:
    status: str
    outputs: dict[str, dict[str, Any]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def validate_visual_output(agent_id: str, output: Mapping[str, Any], shot_ids: set[str]) -> list[str]:
    errors = [f"{agent_id} missing {key}" for key in REQUIRED[agent_id] if key not in output]
    if errors:
        return errors
    if agent_id == "ZF-27":
        plan = output["retopology_plan"]
        for key in ("topology_target", "edge_flow", "deformation_zones", "poly_budget", "acceptance_checks"):
            if not plan.get(key):
                errors.append(f"retopology plan missing {key}")
    elif agent_id == "ZF-30":
        plan = output["grooming_cloth_plan"]
        for key in ("hair_system", "cloth_system", "simulation_constraints", "collision_objects", "acceptance_checks"):
            if not plan.get(key):
                errors.append(f"grooming/cloth plan missing {key}")
    elif agent_id in {"ZF-33", "ZF-34"}:
        key = "vfx_cues" if agent_id == "ZF-33" else "graphics_cues"
        cues = output[key]
        if not isinstance(cues, list) or not cues:
            errors.append(f"{key} must be a non-empty list")
        for cue in cues:
            if cue.get("shot_id") not in shot_ids:
                errors.append(f"{key} references unknown shot {cue.get('shot_id')}")
            if not isinstance(cue.get("start_frame"), int) or not isinstance(cue.get("end_frame"), int) or cue["end_frame"] < cue["start_frame"]:
                errors.append(f"{key} contains invalid frame range")
            if not cue.get("acceptance_checks"):
                errors.append(f"{key} cue is missing acceptance_checks")
            if agent_id == "ZF-34" and not cue.get("safe_area"):
                errors.append("graphics cue must specify a mobile-safe area")
    elif agent_id == "ZF-35":
        plan = output["lookdev_package"]
        for key in ("color_management", "palette", "materials", "lighting"):
            if not plan.get(key):
                errors.append(f"lookdev package missing {key}")
    elif agent_id == "ZF-37":
        plan = output["compositing_plan"]
        for key in ("render_passes", "layers", "node_graph", "output_format", "acceptance_checks"):
            if not plan.get(key):
                errors.append(f"compositing plan missing {key}")
    return errors


def run_visual_department(approved_blueprint: Mapping[str, Any], agent_call: AgentCall) -> VisualDepartmentRun:
    if approved_blueprint.get("approval_status") != "approved":
        return VisualDepartmentRun("blocked", errors=["Approved production blueprint is required"])
    shots = approved_blueprint.get("shot_list")
    if not isinstance(shots, list) or not shots:
        return VisualDepartmentRun("blocked", errors=["Blueprint shot_list is required"])
    shot_ids = {s.get("shot_id") for s in shots if isinstance(s, dict) and s.get("shot_id")}
    if not shot_ids:
        return VisualDepartmentRun("blocked", errors=["Blueprint has no valid shot IDs"])
    outputs: dict[str, dict[str, Any]] = {}
    for agent_id in ("ZF-27", "ZF-30", "ZF-33", "ZF-34", "ZF-35", "ZF-37"):
        agent = get_agent(agent_id)
        try:
            output = dict(agent_call(agent, agent["system_prompt"], {
                "approved_blueprint": dict(approved_blueprint), "previous_outputs": outputs,
                "shot_ids": sorted(shot_ids),
                "execution_mode": "plan_only",
                "rule": "Do not claim Blender execution; return a validated plan for the downstream Blender operator.",
            }))
        except Exception as exc:
            return VisualDepartmentRun("blocked", outputs, [f"{agent_id} executor failed: {exc}"])
        errors = validate_visual_output(agent_id, output, shot_ids)
        if errors:
            return VisualDepartmentRun("needs_revision", outputs, errors)
        outputs[agent_id] = output
    return VisualDepartmentRun("ready_for_human_review", outputs, [])
