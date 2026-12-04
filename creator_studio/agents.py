"""Provider-neutral execution pipeline for the five Topic + Script specialists.

The caller supplies an LLM adapter that returns JSON text. This keeps provider
credentials out of the repository and makes the workflow testable with a fake model.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]
PROMPT_DIR = ROOT / "agents"
KNOWLEDGE_DIR = ROOT / "knowledge"


def _reference_knowledge() -> str:
    base = (KNOWLEDGE_DIR / "reference_storytelling_patterns.md").read_text(encoding="utf-8")
    multi = KNOWLEDGE_DIR / "multi_video_production_intelligence_2026-12-04.md"
    deep = KNOWLEDGE_DIR / "eight_video_deep_audit_addendum_2026-12-04.md"
    parts = [base]
    if multi.is_file():
        parts.append(multi.read_text(encoding="utf-8"))
    if deep.is_file():
        parts.append(deep.read_text(encoding="utf-8"))
    return "\n\n".join(parts)

AgentCall = Callable[[str, str, dict[str, Any]], str]


class AgentOutputError(ValueError):
    """Raised when a specialist returns malformed or incomplete structured output."""


@dataclass
class DepartmentRun:
    topic: dict[str, Any]
    hook: dict[str, Any]
    structure: dict[str, Any]
    research: dict[str, Any]
    script: dict[str, Any] | None
    status: str
    stopped_at: str | None = None


REQUIRED_KEYS = {
    "topic_discovery": ("topics", "recommended_topic_id"),
    "hook_analysis": ("hook_options", "recommended_hook_id"),
    "story_structure": ("beats", "total_seconds", "structure_type"),
    "script_research": ("research_status", "claims", "omit_claim_ids"),
    "original_script_writer": ("narration", "estimated_duration_seconds", "quality_check"),
}


def _parse_json(raw: str, agent_name: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AgentOutputError(f"{agent_name} returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise AgentOutputError(f"{agent_name} output must be a JSON object")
    for key in REQUIRED_KEYS[agent_name]:
        if key not in value:
            raise AgentOutputError(f"{agent_name} output missing required key: {key}")
    if value.get("agent") not in (None, agent_name):
        raise AgentOutputError(f"Expected agent={agent_name!r}, got {value.get('agent')!r}")
    value["agent"] = agent_name
    return value


def _call(agent_call: AgentCall, agent_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    prompt_path = PROMPT_DIR / f"{agent_name}.md"
    if not prompt_path.is_file():
        raise FileNotFoundError(f"Missing agent prompt: {prompt_path}")
    instructions = prompt_path.read_text(encoding="utf-8")
    return _parse_json(agent_call(agent_name, instructions, payload), agent_name)


def run_topic_script_department(
    brief: dict[str, Any],
    agent_call: AgentCall,
    *,
    research_context: list[dict[str, Any]] | None = None,
) -> DepartmentRun:
    """Run Topic Discovery → Hook Analysis → Story Structure → Script Research → Writer.

    research_context must contain sources actually opened/checked by the caller.
    Search snippets alone must not be represented as verified source material.
    """
    target = int(brief.get("target_duration_seconds", 30))
    if not 15 <= target <= 60:
        raise ValueError("target_duration_seconds must be between 15 and 60")

    topic_result = _call(agent_call, "topic_discovery", {
        "brief": brief,
        "reference_knowledge": _reference_knowledge(),
    })
    topics = topic_result.get("topics")
    if not isinstance(topics, list) or not topics:
        raise AgentOutputError("topic_discovery must return at least one topic")
    chosen_id = topic_result.get("recommended_topic_id")
    topic = next((x for x in topics if x.get("topic_id") == chosen_id), None)
    if topic is None:
        raise AgentOutputError("recommended_topic_id does not match a returned topic")

    hook = _call(agent_call, "hook_analysis", {
        "brief": brief, "selected_topic": topic,
        "reference_knowledge": _reference_knowledge(),
    })
    hook_options = hook.get("hook_options")
    if not isinstance(hook_options, list) or not hook_options:
        raise AgentOutputError("hook_analysis must return at least one hook")
    selected_hook = next((x for x in hook_options if x.get("hook_id") == hook.get("recommended_hook_id")), None)
    if selected_hook is None:
        raise AgentOutputError("recommended_hook_id does not match a returned hook")

    structure = _call(agent_call, "story_structure", {
        "brief": brief, "selected_topic": topic, "approved_hook": selected_hook,
        "research_questions": topic.get("research_questions", []),
        "reference_knowledge": (ROOT / "knowledge/reference_storytelling_patterns.md").read_text(encoding="utf-8"),
    })
    if int(structure.get("total_seconds", 0)) != target:
        raise AgentOutputError("story_structure total_seconds must match requested duration")
    beats = structure.get("beats")
    if not isinstance(beats, list) or not beats:
        raise AgentOutputError("story_structure must return non-empty beats")
    if sum(int(b.get("seconds", 0)) for b in beats) != target:
        raise AgentOutputError("story beat seconds must sum to target duration")

    research = _call(agent_call, "script_research", {
        "brief": brief, "selected_topic": topic, "approved_hook": selected_hook,
        "story_structure": structure, "research_context": research_context or [],
        "protocol": (ROOT / "knowledge/research_and_factcheck_protocol.md").read_text(encoding="utf-8"),
    })
    if research.get("research_status") == "blocked":
        return DepartmentRun(topic, hook, structure, research, None, "blocked", "script_research")
    if research.get("research_status") not in ("ready", "limited"):
        raise AgentOutputError("research_status must be ready, limited or blocked")

    script = _call(agent_call, "original_script_writer", {
        "brief": brief, "selected_topic": topic, "approved_hook": selected_hook,
        "story_structure": structure, "research_ledger": research,
        "reference_knowledge": (ROOT / "knowledge/reference_storytelling_patterns.md").read_text(encoding="utf-8"),
    })
    if not 15 <= int(script.get("estimated_duration_seconds", 0)) <= 60:
        raise AgentOutputError("writer estimated duration must be between 15 and 60 seconds")
    if not script.get("narration", "").strip():
        raise AgentOutputError("writer narration cannot be empty")
    if script.get("human_review_required") is not True:
        raise AgentOutputError("human_review_required must remain true")
    checks = script.get("quality_check", {})
    required_checks = ("hook_payoff", "facts_traceable", "plain_language", "visualizable", "no_reference_copying", "duration_in_range")
    failed = [key for key in required_checks if checks.get(key) is not True]
    if failed:
        return DepartmentRun(topic, hook, structure, research, script, "needs_revision", "quality_check:" + ",".join(failed))
    return DepartmentRun(topic, hook, structure, research, script, "ready_for_human_review")


def persist_department_run(store: Any, run: DepartmentRun) -> tuple[int | None, int | None]:
    """Persist a generated idea and script using the existing SQLite MVP schema."""
    if run.script is None:
        return None, None
    topic, script = run.topic, run.script
    duration = int(script.get("estimated_duration_seconds") or topic.get("target_duration_seconds") or 30)
    duration = max(15, min(60, duration))
    cur = store.db.execute(
        """INSERT INTO ideas(title,premise,category,hook,narrative_structure,target_duration_seconds,
           source_refs,originality_notes,status,created_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (topic.get("title", "Untitled topic"), topic.get("premise", ""),
         topic.get("category"), next((h.get("text", "") for h in run.hook.get("hook_options", []) if h.get("hook_id") == run.hook.get("recommended_hook_id")), ""),
         run.structure.get("structure_type", ""), duration,
         json.dumps([s.get("url") for c in run.research.get("claims", []) for s in c.get("sources", []) if s.get("url")]),
         script.get("originality_notes", ""), run.status, datetime.now(timezone.utc).isoformat()),
    )
    idea_id = int(cur.lastrowid)
    script_cur = store.db.execute(
        """INSERT INTO scripts(idea_id,version,narration,estimated_duration_seconds,source_claims,
           originality_check,created_at) VALUES(?,?,?,?,?,?,?)""",
        (idea_id, 1, script["narration"], duration,
         json.dumps(script.get("source_claim_ids_used", [])),
         json.dumps(script.get("quality_check", {})),
         __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()),
    )
    store.db.commit()
    return idea_id, int(script_cur.lastrowid)
