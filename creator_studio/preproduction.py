"""Provider-neutral Pre-production, Planning & Direction pipeline."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / "agents"
KNOWLEDGE_DIR = ROOT / "knowledge"
REFERENCE_AUDITS = {
    "supermarket_reference_01": {"audit": "reference_video_frame_audit_supermarket_01.md", "motion": "reference_video_motion_analysis_supermarket_01.json"},
}
AgentCall = Callable[[str, str, dict[str, Any]], str]
AGENT_ORDER = ("script_breakdown", "visual_direction", "asset_breakdown", "shot_planning", "continuity_review")
REQUIRED = {
    "script_breakdown": ("scenes", "total_seconds", "unresolved_questions"),
    "visual_direction": ("style_summary", "palette", "continuity_invariants", "avoid"),
    "asset_breakdown": ("assets", "missing_requirements", "reuse_plan"),
    "shot_planning": ("shots", "total_seconds", "coverage_notes"),
    "continuity_review": ("readiness", "continuity_issues", "coverage", "production_order", "human_approval_required"),
}

class PreproductionOutputError(ValueError):
    """Malformed or inconsistent specialist output."""

@dataclass
class PreproductionRun:
    breakdown: dict[str, Any]
    visual_direction: dict[str, Any]
    assets: dict[str, Any]
    shot_plan: dict[str, Any]
    review: dict[str, Any]
    status: str

def _parse(raw: str, name: str) -> dict[str, Any]:
    try:
        result = json.loads(raw.strip())
    except json.JSONDecodeError as exc:
        raise PreproductionOutputError(f"{name} returned invalid JSON: {exc}") from exc
    if not isinstance(result, dict):
        raise PreproductionOutputError(f"{name} output must be an object")
    for key in REQUIRED[name]:
        if key not in result:
            raise PreproductionOutputError(f"{name} missing required key: {key}")
    if result.get("agent") not in (None, name):
        raise PreproductionOutputError(f"Expected agent={name}")
    result["agent"] = name
    return result

def _call(agent_call: AgentCall, name: str, payload: dict[str, Any]) -> dict[str, Any]:
    prompt = PROMPT_DIR / f"{name}.md"
    if not prompt.is_file():
        raise FileNotFoundError(f"Missing prompt: {prompt}")
    return _parse(agent_call(name, prompt.read_text(encoding="utf-8"), payload), name)

def _reference_payload(reference_video_ids: list[str] | None, pose_analyses: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """Load only explicitly selected reference knowledge; never silently bias unrelated projects."""
    if not reference_video_ids:
        return {}
    grammar_path = KNOWLEDGE_DIR / "reference_video_visual_grammar.md"
    grammar = grammar_path.read_text(encoding="utf-8") if grammar_path.is_file() else ""
    report_path = KNOWLEDGE_DIR / "multi_video_production_intelligence_2026-12-04.md"
    multi_guide = report_path.read_text(encoding="utf-8") if report_path.is_file() else ""
    deep_path = KNOWLEDGE_DIR / "eight_video_deep_audit_addendum_2026-12-04.md"
    if deep_path.is_file():
        multi_guide += "\n\n" + deep_path.read_text(encoding="utf-8")
    evidence_path = KNOWLEDGE_DIR / "multi_video_production_evidence_2026-12-04.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8")) if evidence_path.is_file() else {}
    evidence_index = {item.get("id"): item for item in evidence.get("videos", [])}
    deep_evidence_path = KNOWLEDGE_DIR / "eight_video_deep_audit_evidence_2026-12-04.json"
    deep_evidence = json.loads(deep_evidence_path.read_text(encoding="utf-8")) if deep_evidence_path.is_file() else {}
    deep_index = {item.get("id"): item for item in deep_evidence.get("videos", [])}
    audits: dict[str, Any] = {}
    unknown: list[str] = []
    for clip_id in reference_video_ids:
        if clip_id in evidence_index:
            audits[clip_id] = {"video_analysis": evidence_index[clip_id], "analysis_method": evidence.get("method", {})}
            if clip_id in deep_index:
                audits[clip_id]["deep_audit_evidence"] = deep_index[clip_id]
            continue
        files = REFERENCE_AUDITS.get(clip_id)
        if files is None:
            unknown.append(clip_id)
            continue
        audit_path = KNOWLEDGE_DIR / files["audit"]
        motion_path = KNOWLEDGE_DIR / files["motion"]
        if audit_path.is_file() and motion_path.is_file():
            audits[clip_id] = {
                "frame_audit": audit_path.read_text(encoding="utf-8"),
                "motion_measurements": json.loads(motion_path.read_text(encoding="utf-8")),
            }
        else:
            unknown.append(clip_id)
    pose_analyses = pose_analyses or {}
    for clip_id in reference_video_ids:
        if clip_id in pose_analyses:
            audits.setdefault(clip_id, {})["per_frame_pose_analysis"] = pose_analyses[clip_id]
    return {
        "reference_video_knowledge": {
            "general_visual_grammar": grammar,
            "multi_video_production_guide": multi_guide,
            "selected_audits": audits,
            "unavailable_reference_video_ids": unknown,
            "instruction": "Use only selected audits relevant to this story. Separate observed evidence, inference and unknowns. Do not copy distinctive expression.",
        }
    }

def _unique_ids(items: list[dict[str, Any]], key: str, label: str) -> set[str]:
    values = [str(item.get(key, "")) for item in items]
    if not values or not all(values) or len(values) != len(set(values)):
        raise PreproductionOutputError(f"{label} IDs must be present and unique")
    return set(values)

def run_preproduction_department(approved_script: dict[str, Any], agent_call: AgentCall, *, production_constraints: dict[str, Any] | None = None, reference_video_ids: list[str] | None = None, reference_pose_analyses: dict[str, dict[str, Any]] | None = None) -> PreproductionRun:
    """Run five specialists; approved script is mandatory; reference audits are opt-in by clip ID."""
    if approved_script.get("approval_status") != "approved":
        raise ValueError("Pre-production requires approval_status='approved'")
    target = int(approved_script.get("target_duration_seconds", 0))
    narration = approved_script.get("narration")
    if target <= 0 or not isinstance(narration, str) or not narration.strip():
        raise ValueError("Approved script requires narration and positive target duration")
    base = {"approved_script": approved_script, "production_constraints": production_constraints or {},
            **_reference_payload(reference_video_ids, reference_pose_analyses)}
    breakdown = _call(agent_call, "script_breakdown", base)
    scenes = breakdown["scenes"]
    if not isinstance(scenes, list) or not scenes:
        raise PreproductionOutputError("script_breakdown must return scenes")
    scene_ids = _unique_ids(scenes, "scene_id", "Scene")
    if int(breakdown["total_seconds"]) != target or sum(int(x.get("duration_seconds", 0)) for x in scenes) != target:
        raise PreproductionOutputError("Scene durations must sum exactly to approved runtime")
    expected = {str(x.get("beat_id")) for x in approved_script.get("beat_map", []) if x.get("beat_id")}
    mapped = {str(x.get("beat_id")) for x in scenes if x.get("beat_id")}
    if expected and not expected.issubset(mapped):
        raise PreproductionOutputError("Every approved beat must map to a scene")
    visual = _call(agent_call, "visual_direction", {**base, "scene_breakdown": breakdown})
    assets = _call(agent_call, "asset_breakdown", {**base, "scene_breakdown": breakdown, "visual_direction": visual})
    asset_items = assets["assets"]
    if not isinstance(asset_items, list):
        raise PreproductionOutputError("assets must be a list")
    asset_ids = _unique_ids(asset_items, "asset_id", "Asset") if asset_items else set()
    shots = _call(agent_call, "shot_planning", {**base, "scene_breakdown": breakdown, "visual_direction": visual, "asset_inventory": assets})
    shot_items = shots["shots"]
    if not isinstance(shot_items, list) or not shot_items:
        raise PreproductionOutputError("shot_planning must return shots")
    _unique_ids(shot_items, "shot_id", "Shot")
    if not scene_ids.issubset({str(x.get("scene_id")) for x in shot_items}):
        raise PreproductionOutputError("Every scene must be covered by at least one shot")
    for shot in shot_items:
        unknown = set(map(str, shot.get("asset_ids", []))) - asset_ids
        if unknown:
            raise PreproductionOutputError(f"Shot {shot.get('shot_id')} references unknown assets: {sorted(unknown)}")
    if int(shots["total_seconds"]) != target or sum(int(x.get("duration_seconds", 0)) for x in shot_items) != target:
        raise PreproductionOutputError("Shot durations must sum exactly to approved runtime")
    review = _call(agent_call, "continuity_review", {**base, "scene_breakdown": breakdown, "visual_direction": visual, "asset_inventory": assets, "shot_plan": shots})
    if review.get("human_approval_required") is not True:
        raise PreproductionOutputError("Human approval must remain required")
    coverage = review.get("coverage", {})
    required = ("all_beats_covered", "all_scenes_shot", "all_assets_resolved", "timing_exact")
    blockers = [x for x in review.get("continuity_issues", []) if x.get("severity") == "blocker"]
    if review.get("readiness") == "blocked" or blockers:
        status = "blocked"
    elif review.get("readiness") != "ready_for_human_approval" or any(coverage.get(k) is not True for k in required):
        status = "needs_revision"
    else:
        status = "ready_for_human_approval"
    return PreproductionRun(breakdown, visual, assets, shots, review, status)

def preproduction_output(run: PreproductionRun) -> dict[str, Any]:
    """Return a JSON-ready downstream production handoff."""
    return {"breakdown": run.breakdown, "visual_direction": run.visual_direction, "assets": run.assets,
            "shot_plan": run.shot_plan, "review": run.review, "status": run.status,
            "human_approval_required": True}
