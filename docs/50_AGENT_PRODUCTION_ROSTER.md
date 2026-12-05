| ZF-05 | Trend Researcher | Intelligence & Research | implemented_contract || ZF-04 | Creator Brain | Intelligence & Research | implemented_contract || ZF-03 | Pattern Analyst | Intelligence & Research | implemented_contract || ZF-01 | Channel Scout | Intelligence & Research | implemented_contract |# Zackdfilms — 50-agent production roster

Exactly 50 specialist roles are registered across ten production departments. This roster is a control document, not a claim that every role is already a deployed autonomous worker.

## Pipeline
Intelligence & Research → Topic & Script → Pre-production → Asset Sourcing → 3D Asset & Scene → Character & Rigging → Cinematography & VFX → Rendering & Compositing → Audio & Editorial → Publishing & Learning.

## Status meanings
- `implemented_contract`: prompts/runtime/schema/tests exist; live external provider execution may still be injected.
- `blender_runtime_partial`, `toolkit_partial`, `motion_qa_only`: limited execution exists; end-to-end department acceptance is incomplete.
- `plan_only`, `skill_reference_only`, `planned`, `scaffold_only`: not yet an autonomous production agent.
- `candidate_only`, `rights_gated`, `draft_only`, `policy_gate`: constrained by evidence or authorization.

## Agent roster
| ID | Agent | Department | Current status |
|---|---|---|---|
| ZF-01 | Channel Scout | Intelligence & Research | metadata_only |
| ZF-02 | Reference Analyst | Intelligence & Research | rights_gated |
| ZF-03 | Pattern Analyst | Intelligence & Research | evidence_linked |
| ZF-04 | Creator Brain | Intelligence & Research | planned |
| ZF-05 | Trend Researcher | Intelligence & Research | planned |
| ZF-06 | Topic Discovery | Topic & Script | implemented_contract |
| ZF-07 | Story Structure | Topic & Script | implemented_contract |
| ZF-08 | Hook Analysis | Topic & Script | implemented_contract |
| ZF-09 | Script Research | Topic & Script | implemented_contract |
| ZF-10 | Original Script Writer | Topic & Script | implemented_contract |
| ZF-11 | Script Breakdown | Pre-production | implemented_contract |
| ZF-12 | Visual Direction | Pre-production | implemented_contract |
| ZF-13 | Asset Breakdown | Pre-production | implemented_contract |
| ZF-14 | Shot Planning | Pre-production | implemented_contract |
| ZF-15 | Continuity Review | Pre-production | implemented_contract |
| ZF-16 | Asset Scout | Asset Sourcing | implemented_contract |
| ZF-17 | Asset License Reviewer | Asset Sourcing | implemented_contract |
| ZF-18 | Model Technical Inspector | Asset Sourcing | implemented_contract |
| ZF-19 | Visual Asset Matcher | Asset Sourcing | implemented_contract |
| ZF-20 | Asset Intake Curator | Asset Sourcing | implemented_contract |
| ZF-21 | Asset Specification | 3D Asset & Scene | implemented_contract |
| ZF-22 | Character Build Planner | 3D Asset & Scene | implemented_contract |
| ZF-23 | Environment & Prop Planner | 3D Asset & Scene | implemented_contract |
| ZF-24 | Materials Lookdev Planner | 3D Asset & Scene | implemented_contract |
| ZF-25 | Scene Assembly Validator | 3D Asset & Scene | implemented_contract |
| ZF-26 | Character Artist | Character & Rigging | blender_runtime_partial |
| ZF-27 | Retopology Specialist | Character & Rigging | skill_reference_only |
| ZF-28 | Rigging Specialist | Character & Rigging | blender_runtime_partial |
| ZF-29 | Motion Animator | Character & Rigging | motion_qa_only |
| ZF-30 | Cloth & Hair Specialist | Character & Rigging | skill_reference_only |
| ZF-31 | Camera Director | Cinematography & VFX | toolkit_partial |
| ZF-32 | Lighting Artist | Cinematography & VFX | toolkit_partial |
| ZF-33 | VFX Artist | Cinematography & VFX | plan_only |
| ZF-34 | Motion Graphics Artist | Cinematography & VFX | plan_only |
| ZF-35 | Look Development Supervisor | Cinematography & VFX | plan_only |
| ZF-36 | Render Pipeline Engineer | Rendering & Compositing | toolkit_partial |
| ZF-37 | Compositing Artist | Rendering & Compositing | plan_only |
| ZF-38 | Render QA Specialist | Rendering & Compositing | implemented_contract |
| ZF-39 | Asset Pipeline Engineer | Rendering & Compositing | toolkit_partial |
| ZF-40 | Export Validator | Rendering & Compositing | implemented_contract |
| ZF-41 | Audio & Sound Designer | Audio & Editorial | implemented_contract |
| ZF-42 | Voice & Narration Editor | Audio & Editorial | implemented_contract |
| ZF-43 | Editorial Assembler | Audio & Editorial | implemented_contract |
| ZF-44 | Caption & Accessibility Editor | Audio & Editorial | implemented_contract |
| ZF-45 | Final Master QA | Audio & Editorial | implemented_contract |
| ZF-46 | Publishing Manager | Publishing & Learning | draft_only |
| ZF-47 | Channel Analytics Analyst | Publishing & Learning | implemented_contract |
| ZF-48 | Performance Learning Agent | Publishing & Learning | planned |
| ZF-49 | Workflow Orchestrator | Publishing & Learning | implemented_contract |
| ZF-50 | Production Safety & Rights Officer | Publishing & Learning | policy_gate |

## Mandatory handoff contract
Every agent handoff must include project ID, schema version, input/output references, evidence/provenance, status, blockers and artifact references. Downstream agents must stop on missing required evidence. Retries must be idempotent. No agent may claim success without an artifact or machine-readable report.

## Production acceptance gates
1. Original script and factual claims have sources.
2. Shot plan, continuity and asset list validate.
3. Asset licence, provenance and technical import evidence exist.
4. Blender scene, character, animation, camera and lighting runtime checks pass.
5. Render frames and final master pass technical QA.
6. Audio, captions and rights checks pass.
7. Publishing remains draft-only until explicit channel authorization.

## Current readiness truth
The first four departments have partial prompt/runtime/evaluation coverage. Blender asset planning and character generation have partial execution; the current MPFB2 build is still under CI/visual acceptance. Audio/editorial/QA contracts exist, but a final audio mix and complete final-video assembly have not yet been demonstrated. The roster is updated only when code and evidence change; no department becomes production-ready from a name or prompt alone.
