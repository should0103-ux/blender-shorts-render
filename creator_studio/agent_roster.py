"""Read-only runtime registry for the canonical Zackdfilms 50-agent roster.

This module routes role metadata only. It deliberately does not pretend that a
role with a planned/partial status has a live model or Blender executor.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ROSTER_PATH = ROOT / "agents" / "AGENT_ROSTER_50.json"
EXECUTABLE_CONTRACT_STATES = {"implemented_contract", "policy_gate", "draft_only"}


def load_roster() -> dict[str, Any]:
    data = json.loads(ROSTER_PATH.read_text(encoding="utf-8"))
    agents = data.get("agents", [])
    if data.get("count") != 50 or len(agents) != 50:
        raise ValueError("Canonical agent roster must contain exactly 50 entries")
    ids = [item.get("id") for item in agents]
    names = [item.get("name") for item in agents]
    if len(set(ids)) != 50 or len(set(names)) != 50:
        raise ValueError("Agent IDs and names must be unique")
    return data


def list_agents(department: str | None = None) -> list[dict[str, Any]]:
    agents = load_roster()["agents"]
    if department is None:
        return agents
    return [item for item in agents if item["department"] == department]


def get_agent(agent_id_or_name: str) -> dict[str, Any]:
    for item in load_roster()["agents"]:
        if item["id"].casefold() == agent_id_or_name.casefold() or item["name"].casefold() == agent_id_or_name.casefold():
            return item
    raise KeyError(f"Unknown Zackdfilms agent: {agent_id_or_name}")


def department_readiness() -> dict[str, dict[str, int]]:
    counts: dict[str, Counter[str]] = {}
    for item in load_roster()["agents"]:
        counts.setdefault(item["department"], Counter())[item["status"]] += 1
    return {department: dict(statuses) for department, statuses in sorted(counts.items())}


def can_execute_contract(agent_id_or_name: str) -> bool:
    """True only when a tested runtime contract is recorded; not a live-provider guarantee."""
    return get_agent(agent_id_or_name)["status"] in EXECUTABLE_CONTRACT_STATES
