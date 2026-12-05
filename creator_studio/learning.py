"""Evidence-backed performance learning contracts; never invent platform metrics."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable, Mapping

from creator_studio.agent_roster import get_agent


@dataclass
class LearningResult:
    status: str
    output: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def validate_learning_input(metrics: Mapping[str, Any], as_of_date: str) -> list[str]:
    errors = []
    try:
        as_of = date.fromisoformat(as_of_date)
        observed = date.fromisoformat(str(metrics.get("observed_at", "")))
    except ValueError:
        return ["metrics observed_at and as_of_date must be YYYY-MM-DD"]
    if not metrics.get("source_ref"):
        errors.append("real platform metrics require source_ref")
    if (as_of - observed).days < 0 or (as_of - observed).days > 30:
        errors.append("performance metrics are stale or future-dated")
    if not isinstance(metrics.get("views"), int) or metrics["views"] < 0:
        errors.append("views must be a non-negative integer")
    if not isinstance(metrics.get("impressions"), int) or metrics["impressions"] < 0:
        errors.append("impressions must be a non-negative integer")
    if metrics.get("impressions", 0) > 0:
        ctr = metrics.get("click_through_rate")
        if not isinstance(ctr, (int, float)) or not 0 <= ctr <= 1:
            errors.append("click_through_rate must be a ratio between 0 and 1")
    if not isinstance(metrics.get("average_view_duration_seconds"), (int, float)) or metrics.get("average_view_duration_seconds", -1) < 0:
        errors.append("average_view_duration_seconds must be non-negative")
    return errors


def run_performance_learning(metrics: Mapping[str, Any], as_of_date: str,
                             agent_call: Callable[[dict[str, Any], str, dict[str, Any]], Mapping[str, Any]]) -> LearningResult:
    errors = validate_learning_input(metrics, as_of_date)
    if errors:
        return LearningResult("blocked", errors=errors)
    agent = get_agent("ZF-48")
    try:
        output = dict(agent_call(agent, agent["system_prompt"], {
            "metrics": dict(metrics),
            "rules": ["Use only supplied platform metrics", "Do not infer causation from correlation",
                      "State uncertainty", "Recommend one-variable experiments",
                      "Define a measurable success criterion and sample window"],
        }))
    except Exception as exc:
        return LearningResult("blocked", errors=[f"learning executor failed: {exc}"])
    experiments = output.get("experiments")
    if not isinstance(experiments, list) or not experiments:
        return LearningResult("needs_revision", errors=["learning output requires experiments"])
    for item in experiments:
        for key in ("experiment_id", "hypothesis", "single_change", "primary_metric", "success_criterion", "sample_window"):
            if not item.get(key):
                return LearningResult("needs_revision", errors=[f"experiment missing {key}"])
        if item.get("causal_claim") is True:
            return LearningResult("needs_revision", errors=["observational metrics cannot establish causation"])
    refs = output.get("evidence_refs")
    if not isinstance(refs, list) or metrics["source_ref"] not in refs:
        return LearningResult("needs_revision", errors=["learning output must cite the supplied metrics source"])
    output["evidence_checked_as_of"] = as_of_date
    return LearningResult("ready_for_human_review", output, [])
