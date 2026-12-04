# Zackdfilms Department Registry

This file is the persistent index of department work. Update it whenever a department reaches a reviewable milestone. The repository is the durable source of truth; do not rely on chat history to reconstruct completed work.

## Completion and preservation policy

A department is recorded here only when its implementation, agent instructions, knowledge assets, schemas, evaluation cases, tests, and setup/usage documentation have been committed to a named Git branch. Record CI and pull-request status separately from implementation status.

For every new department:
1. Create a dedicated branch and preserve all work in Git commits.
2. Add specialist instructions under `agents/`.
3. Add runtime/orchestration code under `creator_studio/`.
4. Add schemas, knowledge assets, and evaluation fixtures where relevant.
5. Add automated tests and a CI workflow.
6. Document setup, inputs, outputs, dependencies, limitations, and human approval gates.
7. Update this registry with branch, PR, commit, CI status, deliverables, and unresolved blockers.
8. Never label a department production-ready until its real integrations and representative end-to-end runs have been verified.

## Department status

| Department | Scope | Branch | Pull request | Status |
|---|---|---|---|---|
| 1. Topic + Script | Topic discovery, story structure, hook analysis, script research, original script writing | `feature/topic-script-department-v1` | [PR #3](https://github.com/should0103-ux/blender-shorts-render/pull/3) | Implemented as a provider-neutral orchestration and validation layer; external model/research adapters still need wiring and live verification |
| 2. Pre-production, Planning & Direction | Script breakdown, visual direction, asset breakdown, shot planning, continuity review | `feature/preproduction-planning-direction-v1` | [PR #4](https://github.com/should0103-ux/blender-shorts-render/pull/4) | Implemented as a provider-neutral orchestration and validation layer; human approval required before asset creation/animation |
| 3. Blender Asset & Scene Production | Asset specification, character build planning, environment/prop planning, materials/lookdev, scene assembly validation | `feature/blender-asset-scene-production-v1` | [PR #5](https://github.com/should0103-ux/blender-shorts-render/pull/5) | Initial implementation committed; PR open. Plan-only handoff, no Blender execution or real asset creation yet; CI pending |

## Department 1 — Topic + Script

Specialists:
- Topic Discovery
- Story Structure
- Hook Analysis
- Script Research
- Original Script Writer

Key assets:
- `agents/topic_discovery.md`
- `agents/story_structure.md`
- `agents/hook_analysis.md`
- `agents/script_research.md`
- `agents/original_script_writer.md`
- `creator_studio/agents.py`
- `schemas/topic_script_outputs.json`
- `knowledge/reference_storytelling_patterns.md`
- `knowledge/research_and_factcheck_protocol.md`
- `evals/topic_script_cases.json`
- `tests/test_agents.py`
- `docs/TOPIC_SCRIPT_DEPARTMENT_V1.md`

## Department 2 — Pre-production, Planning & Direction

Specialists:
- Script Breakdown
- Visual Direction
- Asset Breakdown
- Shot Planning
- Continuity Review

Key assets:
- `agents/script_breakdown.md`
- `agents/visual_direction.md`
- `agents/asset_breakdown.md`
- `agents/shot_planning.md`
- `agents/continuity_review.md`
- `creator_studio/preproduction.py`
- `schemas/preproduction_outputs.json`
- `knowledge/reference_video_visual_grammar.md`
- `knowledge/reference_video_frame_audit_supermarket_01.md`
- `knowledge/reference_video_motion_analysis_supermarket_01.json`
- `tools/analyze_reference_video.py`
- `evals/preproduction_cases.json`
- `evals/reference_video_motion_cases.json`
- `tests/test_preproduction.py`
- `docs/PREPRODUCTION_PLANNING_DIRECTION_V1.md`
- `docs/POSE_TRACKING_SETUP.md`

Reference-video analysis boundaries:
- The supermarket clip's image-motion analysis is committed as reusable knowledge.
- Global affine motion is a camera-motion proxy, not guaranteed camera ground truth.
- Residual optical flow is not semantic person or limb tracking.
- Pose tracking must not be described as verified on the reference clip until model inference has actually been run and its output inspected.
- Model-weight fine-tuning has not been performed; current training consists of prompts, structured knowledge, runtime wiring, and evaluation fixtures.

## Department 3 — Blender Asset & Scene Production

Specialists:
- Asset Specification
- Character Build Planner
- Environment & Prop Build Planner
- Materials & Look Development Planner
- Scene Assembly & Validation

Key assets:
- `agents/asset_specification.md`
- `agents/character_build_planner.md`
- `agents/environment_prop_build_planner.md`
- `agents/materials_lookdev_planner.md`
- `agents/scene_assembly_validator.md`
- `creator_studio/production.py`
- `schemas/production_outputs.json`
- `evals/production_cases.json`
- `tests/test_production.py`
- `docs/BLENDER_ASSET_SCENE_PRODUCTION_V1.md`
- `.github/workflows/production-tests.yml`

Execution boundaries:
- Current implementation generates a validated plan-only handoff.
- It does not create or modify Blender assets/scenes or render frames.
- Existing .blend files and renderer baseline remain read-only.
- A Blender execution adapter, versioned output/rollback policy and real-scene validation remain future work.
- Human approval is mandatory before execution.

## Verification ledger

- Topic + Script: previous CI pass recorded in project handoff (run 47232136787); re-check current branch/PR before merging.
- Pre-production: CI pass recorded for commit `bac3527fe03aa0c1dddd460b503f221839a01101` (run [47235759244](https://github.com/should0103-ux/blender-shorts-render/actions/runs/47235759244)).
- Blender Asset & Scene Production: workflow added; CI pending as of this registry update.
- Pull requests are not considered merged merely because CI passes. Confirm merge state in GitHub before calling a department integrated into the base branch.

## Next department

Continue from this department's validated plan contract. The next logical production layer is a non-destructive Blender execution/automation adapter, but only after this department's tests and PR are validated. Do not recreate existing analysis or modify the renderer baseline.
