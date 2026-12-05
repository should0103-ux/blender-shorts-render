"""Evidence-gated runtime for Intelligence & Research specialist roles."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Mapping

from creator_studio.agent_roster import get_agent

AgentCall = Callable[[dict[str, Any], str, dict[str, Any]], Mapping[str, Any]]
REQUIRED = {
    "ZF-01": ("channels", "recommended_channel_ids"),
    "ZF-03": ("patterns",),
    "ZF-04": ("opportunities", "recommended_opportunity_id"),
    "ZF-05": ("trend_assessment", "source_refs", "freshness_status"),
}


@dataclass
class IntelligenceRun:
    status: str
    outputs: dict[str, dict[str, Any]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def _valid_evidence_rows(rows: Any, label: str) -> list[str]:
    if not isinstance(rows, list) or not rows:
        return [f"{label} must be a non-empty list"]
    errors = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or not row.get("source_ref"):
            errors.append(f"{label}[{index}] missing source_ref")
    return errors


def validate_intelligence_output(agent_id: str, output: Mapping[str, Any]) -> list[str]:
    errors = []
    for key in REQUIRED[agent_id]:
        if key not in output:
            errors.append(f"{agent_id} missing required field {key}")
    if errors:
        return errors
    if agent_id == "ZF-01":
        channels = output["channels"]
        ids = [c.get("channel_id") for c in channels if isinstance(c, dict)]
        if not ids or len(ids) != len(set(ids)):
            errors.append("channel IDs must be present and unique")
        refs = {c.get("source_ref") for c in channels if isinstance(c, dict)}
        if not set(output["recommended_channel_ids"]).issubset(refs | set(ids)):
            errors.append("recommended channels must reference discovered channel IDs")
    elif agent_id == "ZF-03":
        for pattern in output["patterns"]:
            if not pattern.get("pattern_id") or not pattern.get("evidence_refs"):
                errors.append("each pattern requires pattern_id and evidence_refs")
    elif agent_id == "ZF-04":
        opportunities = output["opportunities"]
        ids = [x.get("opportunity_id") for x in opportunities if isinstance(x, dict)]
        if output["recommended_opportunity_id"] not in ids:
            errors.append("recommended opportunity must match a returned opportunity")
        if any(not x.get("originality_angle") for x in opportunities):
            errors.append("every opportunity requires a distinct originality_angle")
    elif agent_id == "ZF-05":
        if output["freshness_status"] not in {"fresh", "stale", "insufficient"}:
            errors.append("freshness_status must be fresh, stale or insufficient")
        if not output["source_refs"]:
            errors.append("trend assessment requires source_refs")
    return errors


def run_intelligence_department(
    brief: Mapping[str, Any],
    evidence_pack: Mapping[str, Any],
    agent_call: AgentCall,
) -> IntelligenceRun:
    """Run four research agents using only supplied evidence; never invent live discovery."""
    as_of = brief.get("as_of_date")
    try:
        as_of_date = date.fromisoformat(str(as_of))
    except ValueError:
        return IntelligenceRun("blocked", errors=["brief.as_of_date must be YYYY-MM-DD"])
    channels = evidence_pack.get("channel_observations", [])
    references = evidence_pack.get("reference_observations", [])
    trends = evidence_pack.get("trend_observations", [])
    for rows, label in ((channels, "channel_observations"),
                        (references, "reference_observations"),
                        (trends, "trend_observations")):
        errors = _valid_evidence_rows(rows, label)
        if errors:
            return IntelligenceRun("blocked", errors=errors)
    outputs: dict[str, dict[str, Any]] = {}
    jobs = (
        ("ZF-01", {"brief": dict(brief), "channel_observations": channels}),
        ("ZF-03", {"brief": dict(brief), "reference_observations": references}),
        ("ZF-04", {"brief": dict(brief), "channel_scout": None, "pattern_analysis": None}),
        ("ZF-05", {"brief": dict(brief), "trend_observations": trends}),
    )
    for agent_id, payload in jobs:
        if agent_id == "ZF-04":
            payload["channel_scout"] = outputs["ZF-01"]
            payload["pattern_analysis"] = outputs["ZF-03"]
        agent = get_agent(agent_id)
        try:
            output = dict(agent_call(agent, agent["system_prompt"], payload))
        except Exception as exc:
            return IntelligenceRun("blocked", outputs, [f"{agent_id} executor failed: {exc}"])
        errors = validate_intelligence_output(agent_id, output)
        if errors:
            return IntelligenceRun("needs_revision", outputs, errors)
        if agent_id == "ZF-05":
            dated = []
            for row in trends:
                try:
                    dated.append(date.fromisoformat(str(row.get("observed_at", ""))))
                except ValueError:
                    return IntelligenceRun("blocked", outputs, ["trend observation has invalid observed_at date"])
            fresh = all(0 <= (as_of_date - day).days <= 30 for day in dated)
            if not fresh or output["freshness_status"] != "fresh":
                return IntelligenceRun("blocked", outputs, ["trend evidence is stale or not declared fresh"])
            output["evidence_checked_as_of"] = as_of
        outputs[agent_id] = output
    return IntelligenceRun("ready_for_human_review", outputs, [])
