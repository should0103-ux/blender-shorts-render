# Zackdfilms Department Registry

Canonical durable project index. Update this file whenever a department reaches a reviewable milestone. Keep source assets, agent instructions, schemas, evaluations, tests, and implementation in this repository; do not rely on chat history as the sole copy.

Last verified: 2026-12-04 (UTC).

## Working rules
- Read `PROJECT_MASTER_BRIEF.md` and the supporting project documents before starting or changing a department.
- Preserve existing Blender build/render workflows.
- Treat transcript/video references as sources for transferable methods, not material to copy verbatim or reproduce shot-for-shot.
- "Training" means curated knowledge, agent instructions, orchestration, evaluation fixtures and verified adapters; do not claim model-weight fine-tuning unless it actually occurs.
- Record what is implemented separately from what has been executed and validated on real media.
- Human approval is required at the defined production/publication gates.
- Never mark a department production-ready solely because unit tests pass.

## Department register

| Department | Scope | Durable assets | Current state |
|---|---|---|---|
| Creator Studio architecture | Overall system blueprint, deployment boundaries, agent contracts, data model, integrations and build phases | Architecture branch `architecture/creator-studio-v1`; PR #2 | Implemented as a reviewable architecture proposal; PR open, not merged |
| Topic + Script v1 | Topic discovery, story structure, hook analysis, script research, original script writing | `agents/topic_discovery.md`, `agents/story_structure.md`, `agents/hook_analysis.md`, `agents/script_research.md`, `agents/original_script_writer.md`; `creator_studio/agents.py`; `knowledge/reference_storytelling_patterns.md`; `knowledge/research_and_factcheck_protocol.md`; `schemas/topic_script_outputs.json`; `evals/topic_script_cases.json`; `tests/test_agents.py`; `docs/TOPIC_SCRIPT_DEPARTMENT_V1.md` | Implementation and tests exist; PR #3 open, not merged. Provider-neutral; requires injected LLM and verified research context |
| Pre-production, Planning & Direction v1 | Script breakdown, visual direction, asset breakdown, shot planning, continuity review | `agents/script_breakdown.md`, `agents/visual_direction.md`, `agents/asset_breakdown.md`, `agents/shot_planning.md`, `agents/continuity_review.md`; `creator_studio/preproduction.py`; `schemas/preproduction_outputs.json`; `evals/preproduction_cases.json`; `tests/test_preproduction.py`; `docs/PREPRODUCTION_PLANNING_DIRECTION_V1.md` | Implementation and CI tests exist; PR #4 open, not merged. Human approval required before production |
| Reference-video analysis | Reusable frame/camera-motion analysis and structured visual grammar for selected reference clips | `tools/analyze_reference_video.py`; `knowledge/reference_video_visual_grammar.md`; `knowledge/reference_video_frame_audit_supermarket_01.md`; `knowledge/reference_video_motion_analysis_supermarket_01.json`; `evals/reference_video_motion_cases.json` | OpenCV analysis executed on recovered 968-frame supermarket Library clip. Global affine is only a camera-motion proxy; residual flow is not semantic subject tracking |
| Pose tracking adapter | Optional framewise body-landmark tracking for selected clips | `tools/analyze_reference_pose.py`; `docs/POSE_TRACKING_SETUP.md`; `requirements-pose-analysis.txt`; pose evaluation fixtures and runtime injection in `creator_studio/preproduction.py` | Adapter implemented and unit/CI tested. Real MediaPipe inference on the 968-frame clip is NOT yet executed because package/model weights were unavailable in the analysis environment. Do not describe pose results as measured until inference output is produced and checked |

## Reference libraries

- Transcript collection: Creator Reference Library file `youtube-transcripts.txt` (91,708 bytes; 1,659 lines). Preserve it; do not ask the user to upload it again unless the Library copy is genuinely unavailable.
- Recovered supermarket reference clip: Library `video.mp4`, 32.298933 seconds, 480x854, 29.97002997 FPS, 968 frames. This was recovered from the Library; Gmail attachment bytes were not independently retrieved, so do not claim it is verified byte-identical to a Gmail attachment.
- Earlier atmospheric reference observations are documented in `knowledge/reference_video_visual_grammar.md`; distinguish recorded observations from any future fresh media audit.

## Pull-request / branch map

- PR #2: https://github.com/should0103-ux/blender-shorts-render/pull/2 — `architecture/creator-studio-v1` -> `main` (open, draft, not merged).
- PR #3: https://github.com/should0103-ux/blender-shorts-render/pull/3 — `feature/topic-script-department-v1` -> `architecture/creator-studio-v1` (open, not merged).
- PR #4: https://github.com/should0103-ux/blender-shorts-render/pull/4 — `feature/preproduction-planning-direction-v1` -> `feature/topic-script-department-v1` (open, not merged).
- PR #4 latest verified head at registry creation: `191e72b89a97831d870a15b69544ecb36f9f1c68`. Re-check live branch/PR state before relying on this SHA.

## Resume checklist for every new session
1. Read this registry and `PROJECT_MASTER_BRIEF.md`, then the relevant department docs.
2. Check PR/branch heads and CI status; never assume a previous chat's status is still current.
3. Reuse committed knowledge, evaluation fixtures and reference IDs rather than repeating analysis.
4. For new work, commit the source, tests, docs and status update together where practical.
5. Record inference/execution status and limitations explicitly.
6. Keep a clear next action for each incomplete department.

## Completion definition
A department is "implemented" when its code, agent contracts, schemas, docs and tests are committed. It is "validated" only to the extent its tests and stated integration checks pass. It is "production-ready" only after required live adapters, real-media runs, operational credentials/configuration, human approval workflow and end-to-end acceptance checks have been completed. These labels must not be conflated.
