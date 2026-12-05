"""Provider-neutral orchestration for non-Blender post-production departments."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / "agents"
KNOWLEDGE_PATH = ROOT / "knowledge" / "non_blender_department_training_2026-12-05.md"
AgentCall = Callable[[str, str, dict[str, Any]], str]
REQUIRED = {
    "audio_sound_design": ("cue_sheet", "mix_plan", "unknowns", "rights_blockers", "human_review_required"),
    "editorial_assembly": ("timeline", "total_duration_seconds", "caption_plan", "human_review_required"),
    "postproduction_qa": ("status", "checks", "blockers", "human_review_required"),
    "publishing_distribution": ("package_status", "platform_variants", "publish_authorized", "human_approval_required"),
    "performance_analytics": ("status", "metrics_summary", "retention_diagnosis", "hypotheses", "next_tests", "human_review_required"),
}

class PostproductionOutputError(ValueError):
    """Raised for malformed or unsafe specialist output."""

@dataclass
class PostproductionRun:
    audio: dict[str, Any]
    edit: dict[str, Any]
    qa: dict[str, Any]
    publishing: dict[str, Any] | None
    analytics: dict[str, Any] | None
    status: str

def _parse(raw: str, name: str) -> dict[str, Any]:
    try:
        value = json.loads(raw.strip())
    except json.JSONDecodeError as exc:
        raise PostproductionOutputError(f"{name} returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise PostproductionOutputError(f"{name} output must be an object")
    for key in REQUIRED[name]:
        if key not in value:
            raise PostproductionOutputError(f"{name} missing required key: {key}")
    if value.get("agent") not in (None, name):
        raise PostproductionOutputError(f"Expected agent={name!r}")
    value["agent"] = name
    return value

def _call(agent_call: AgentCall, name: str, payload: dict[str, Any]) -> dict[str, Any]:
    prompt_path = PROMPT_DIR / f"{name}.md"
    if not prompt_path.is_file():
        raise FileNotFoundError(f"Missing prompt: {prompt_path}")
    instructions = prompt_path.read_text(encoding="utf-8")
    if KNOWLEDGE_PATH.is_file():
        instructions += "\n\n" + KNOWLEDGE_PATH.read_text(encoding="utf-8")
    return _parse(agent_call(name, instructions, payload), name)

def run_non_blender_departments(
    approved_package: dict[str, Any],
    agent_call: AgentCall,
    *,
    performance_data: dict[str, Any] | None = None,
) -> PostproductionRun:
    """Run audio -> edit -> QA -> publishing draft; analytics requires real data.

    This function never creates a rendered master, publishes, or schedules content.
    """
    if approved_package.get("approval_status") != "approved":
        raise ValueError("An approved_package is required")
    audio = _call(agent_call, "audio_sound_design", {"approved_package": approved_package})
    edit = _call(agent_call, "editorial_assembly", {
        "approved_package": approved_package, "audio_plan": audio,
    })
    qa = _call(agent_call, "postproduction_qa", {
        "approved_package": approved_package, "audio_plan": audio,
        "edit_plan": edit, "rendered_master": approved_package.get("rendered_master"),
    })
    if qa["status"] not in ("pass", "needs_revision", "blocked"):
        raise PostproductionOutputError("QA status must be pass, needs_revision or blocked")
    if qa.get("human_review_required") is not True:
        raise PostproductionOutputError("QA must require human review")
    publishing = None
    if qa["status"] == "pass":
        publishing = _call(agent_call, "publishing_distribution", {
            "approved_package": approved_package, "qa_report": qa,
        })
        if publishing.get("publish_authorized") is not False:
            raise PostproductionOutputError("Publishing must keep publish_authorized=false")
        if publishing.get("human_approval_required") is not True:
            raise PostproductionOutputError("Publishing must require human approval")
    analytics = None
    if performance_data is not None:
        analytics = _call(agent_call, "performance_analytics", {
            "published_video": approved_package.get("published_video", {}),
            "performance_data": performance_data, "edit_timeline": edit,
        })
        if analytics.get("status") not in ("analyzed", "awaiting_metrics", "insufficient_data"):
            raise PostproductionOutputError("Invalid analytics status")
        if analytics.get("human_review_required") is not True:
            raise PostproductionOutputError("Analytics must require human review")
    status = "ready_for_human_review" if qa["status"] == "pass" else qa["status"]
    return PostproductionRun(audio, edit, qa, publishing, analytics, status)
