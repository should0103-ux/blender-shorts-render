# Topic + Script Department v1

## Status

The department now has five distinct specialist contracts, a provider-neutral execution pipeline, shared storytelling knowledge, a research/fact-check protocol, structured output requirements, an evaluation fixture set and automated tests.

The runtime does not contain a provider API key or vendor-specific network client. To execute live model calls, the application must inject an `agent_call(agent_name, instructions, payload) -> JSON string` adapter. This is deliberate: credentials remain outside source control, and the workflow can be tested without network access.

## Agent sequence

1. Topic Discovery — 3–5 original, researchable topic candidates and a recommendation.
2. Hook Analysis — 3 different truthful hooks, curiosity gap and payoff promise.
3. Story Structure — genre-appropriate beats whose seconds sum to the target duration.
4. Script Research — atomic claim ledger, sources, confidence, caveats and explicit block/omit decisions.
5. Original Script Writer — fresh narration, beat map, source-claim IDs, duration estimate and quality checks.

## Running

From the repository root:

```python
from creator_studio.agents import run_topic_script_department, persist_department_run
from creator_studio.topic_script import TopicScriptStore

def agent_call(agent_name, instructions, payload):
    # Call your configured LLM provider here and return strict JSON text.
    # Do not put API keys in this repository.
    return provider.generate_json(instructions=instructions, input=payload)

result = run_topic_script_department(
    {"seed": "A user-approved idea", "target_duration_seconds": 30, "language": "en"},
    agent_call,
    research_context=[],  # supply opened and checked source records
)
if result.status == "ready_for_human_review":
    store = TopicScriptStore("data/creator_studio.sqlite3")
    persist_department_run(store, result)
    store.close()
```

`research_context` must contain actual opened/checked source records. Search snippets alone are not evidence. The runtime blocks the writer if the research specialist returns `research_status: "blocked"`.

## Quality gates

- 15–60 second target, matching beat-time allocation.
- JSON shape and required fields validated at every handoff.
- Writer output must include human review.
- Failed writer quality checks return `needs_revision`.
- Unsupported central claims stop before writing.
- Script source claims and originality notes are persisted with the script.
- Human approval remains mandatory before production or publication.

## Knowledge provenance

- `knowledge/reference_storytelling_patterns.md` abstracts high-level techniques from the user-supplied transcript collection. It is not a line bank or imitation prompt.
- `knowledge/research_and_factcheck_protocol.md` defines source hierarchy, claim ledger, contradiction handling and stop conditions. It includes public agent-design and people-first content guidance.
- `agents/*.md` are the five specialist instructions.
- `evals/topic_script_cases.json` covers science, disputed business history, historical explainers, fiction and unsupported claims.
- `tests/test_agents.py` uses a fake model to test orchestration, blocking, duration, JSON validation, quality failure and persistence.

## Not claimed complete

- A live LLM provider adapter or API credentials.
- A connected live web-search adapter for the research specialist.
- A production dashboard, queues, monitoring or Postgres/Supabase migration.
- Measured creative quality or retention outcomes on a human-rated benchmark.
- CI success until the new workflow run reports green.

This is a complete, testable department foundation and orchestration layer; live model-provider wiring and editorial validation remain deployment steps.
