"""Fail-closed execution coordinator for the canonical 50 Zackdfilms roles.

The coordinator is provider-neutral: callers inject an executor for actual model/tool
execution. It validates evidence-bearing handoffs, dependency gates and idempotency
keys; it never pretends a prompt alone is a running agent.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

from creator_studio.agent_roster import get_agent, list_agents

SCHEMA_VERSION = "1.0"
REQUIRED_HANDOFF = {
    "agent_id", "status", "summary", "inputs_used", "outputs", "evidence",
    "blockers", "next_agent", "schema_version",
}
VALID_STATUSES = {"complete", "needs_review", "blocked"}
DEPENDENCIES = {
    "ZF-04": ("ZF-01", "ZF-03"), "ZF-05": ("ZF-04",),
    "ZF-06": ("ZF-04", "ZF-05"),
    "ZF-07": ("ZF-06",), "ZF-08": ("ZF-06",),
    "ZF-09": ("ZF-06", "ZF-07", "ZF-08"),
    "ZF-10": ("ZF-06", "ZF-07", "ZF-08", "ZF-09"),
    "ZF-11": ("ZF-10",), "ZF-16": ("ZF-15",),
    "ZF-21": ("ZF-20",), "ZF-26": ("ZF-21", "ZF-22"),
    "ZF-28": ("ZF-26",), "ZF-29": ("ZF-28",),
    "ZF-31": ("ZF-29",), "ZF-36": ("ZF-31", "ZF-32"),
    "ZF-41": ("ZF-36",), "ZF-43": ("ZF-36",),
    "ZF-45": ("ZF-41", "ZF-43"), "ZF-46": ("ZF-45",), "ZF-48": ("ZF-47",),
    "ZF-27": ("ZF-26",), "ZF-30": ("ZF-26",),
    "ZF-33": ("ZF-31", "ZF-32"), "ZF-34": ("ZF-31",),
    "ZF-35": ("ZF-32",), "ZF-37": ("ZF-35", "ZF-36"),
    "ZF-38": ("ZF-36",), "ZF-40": ("ZF-38", "ZF-45"),
    "ZF-42": ("ZF-10",), "ZF-44": ("ZF-10",),
}
Executor = Callable[[dict[str, Any], str, dict[str, Any]], Mapping[str, Any]]


@dataclass
class AgentExecution:
    agent_id: str
    status: str
    handoff: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def _stable_key(agent_id: str, payload: Mapping[str, Any]) -> str:
    encoded = json.dumps({"agent_id": agent_id, "payload": payload}, sort_keys=True, default=str)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def validate_handoff(agent_id: str, raw: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_HANDOFF - set(raw)
    if missing:
        errors.append("missing handoff fields: " + ", ".join(sorted(missing)))
        return errors
    if raw.get("agent_id") != agent_id:
        errors.append("handoff agent_id does not match dispatched agent")
    if raw.get("schema_version") != SCHEMA_VERSION:
        errors.append("unsupported handoff schema_version")
    if raw.get("status") not in VALID_STATUSES:
        errors.append("status must be complete, needs_review or blocked")
    if not isinstance(raw.get("summary"), str) or not raw["summary"].strip():
        errors.append("summary must be non-empty text")
    for key in ("inputs_used", "outputs", "evidence", "blockers"):
        if not isinstance(raw.get(key), list):
            errors.append(f"{key} must be a list")
    if raw.get("status") == "complete" and not raw.get("outputs"):
        errors.append("complete handoff must reference at least one output")
    if raw.get("status") == "complete" and not raw.get("evidence"):
        errors.append("complete handoff must include evidence")
    if raw.get("status") == "blocked" and not raw.get("blockers"):
        errors.append("blocked handoff must explain its blockers")
    return errors


def execute_agent(
    agent_id_or_name: str,
    payload: Mapping[str, Any],
    executor: Executor,
    *,
    dependency_handoffs: Mapping[str, Mapping[str, Any]] | None = None,
    idempotency_cache: dict[str, dict[str, Any]] | None = None,
) -> AgentExecution:
    """Execute one registered role only after its required predecessor handoffs pass."""
    agent = get_agent(agent_id_or_name)
    agent_id = agent["id"]
    if agent["status"] in {"planned", "plan_only", "skill_reference_only", "scaffold_only",
                           "metadata_only", "candidate_only", "rights_gated"}:
        return AgentExecution(agent_id, "blocked", errors=[
            f"role is not execution-enabled (registry status: {agent['status']})"
        ])
    deps = dependency_handoffs or {}
    required = tuple(agent.get("depends_on", [])) or DEPENDENCIES.get(agent_id, ())
    for dep_id in required:
        dep = deps.get(dep_id)
        if not dep or dep.get("status") != "complete":
            return AgentExecution(agent_id, "blocked", errors=[f"required dependency {dep_id} is not complete"])
        if validate_handoff(dep_id, dep):
            return AgentExecution(agent_id, "blocked", errors=[f"dependency {dep_id} has invalid handoff"])
    key = _stable_key(agent_id, payload)
    cache = idempotency_cache if idempotency_cache is not None else {}
    if key in cache:
        return AgentExecution(agent_id, cache[key]["status"], dict(cache[key]))
    try:
        result = dict(executor(agent, agent["system_prompt"], {
            "agent_id": agent_id, "project_payload": dict(payload),
            "dependency_handoffs": dict(deps), "idempotency_key": key,
            "handoff_schema": sorted(REQUIRED_HANDOFF),
            "rules": ["Never invent evidence", "Never claim completion without outputs and evidence",
                      "Block on missing prerequisites", "Preserve rights and approval gates"],
        }))
    except Exception as exc:
        return AgentExecution(agent_id, "blocked", errors=[f"executor failed: {type(exc).__name__}: {exc}"])
    errors = validate_handoff(agent_id, result)
    if errors:
        return AgentExecution(agent_id, "needs_review", handoff=result, errors=errors)
    cache[key] = result
    return AgentExecution(agent_id, result["status"], handoff=result)


def readiness_snapshot() -> dict[str, Any]:
    agents = list_agents()
    counts = {a["status"]: 0 for a in agents}
    for agent in agents:
        counts[agent["status"]] += 1
    return {
        "registered": len(agents),
        "implemented_contracts": counts.get("implemented_contract", 0),
        "partial_execution": sum(counts.get(s, 0) for s in
                                 ("blender_runtime_partial", "toolkit_partial", "motion_qa_only")),
        "not_ready_or_restricted": len(agents) - counts.get("implemented_contract", 0)
                                   - sum(counts.get(s, 0) for s in
                                         ("blender_runtime_partial", "toolkit_partial", "motion_qa_only")),
        "provider_execution_required": True,
        "all_agents_live": False,
    }
