# Zackdfilms Department Registry

This file is the durable handoff index for completed and in-progress departments. Update it whenever a department reaches a meaningful milestone. Keep source assets, agent instructions, runtime code, schemas, tests, evaluation fixtures, and setup docs in Git; do not rely on chat history as the only copy.

## Persistence rule

- A department is **saved in Git** only when its files are committed to a named branch.
- A department is **integrated** only after its pull request is merged into the agreed base branch.
- A department is **operationally verified** only after its real external dependencies are configured and an end-to-end run succeeds.
- Never describe an open PR, unexecuted model inference, or an adapter contract as fully deployed/trained.
- Preserve reference files and prior analyses; do not ask the user to upload them again when they are already in the Creator Reference Library or repository.

## Department register

| Department | Scope | Durable location | Current state |
|---|---|---|---|
| Creator Studio architecture | Overall system blueprint, agent architecture, data/storage and deployment boundaries | PR #2; branch `architecture/creator-studio-v1` | Saved in Git; integration status must be checked before claiming merged |
| Topic + Script v1 | Topic discovery, story structure, hook analysis, script research, original script writing; schemas, evaluations, tests, CI, SQLite persistence | PR #3; branch `feature/topic-script-department-v1` | Saved in Git; PR open; provider adapter/live research still injected at runtime |
| Pre-production, Planning & Direction v1 | Script breakdown, visual direction, asset breakdown, shot planning, continuity review; runtime, schemas, evals, tests, CI | PR #4; branch `feature/preproduction-planning-direction-v1` | Saved in Git; PR open; human approval gate remains |
| Reference-video motion analysis | Framewise image-motion/camera proxy estimates, residual flow, cut candidates, audit and reusable OpenCV analyzer | PR #4 knowledge and tools paths | Saved in Git; image-space proxy only, not calibrated world-space camera truth |
| Reference-video pose adapter | Optional MediaPipe Pose Landmarker video-mode adapter; setup and eval fixtures | PR #4: `tools/analyze_reference_pose.py`, `requirements-pose-analysis.txt`, `docs/POSE_TRACKING_SETUP.md` and related tests | Adapter and tests saved in Git; actual inference on the 968-frame reference clip is NOT yet executed because package/model weights were unavailable in the analysis environment |
| Production Asset Sourcing & Intake v1 | Discover reusable free models, review exact licences, technical/visual fit and provenance | PR #6; `creator_studio/asset_sourcing.py`, `creator_studio/catalog_adapters.py`, `knowledge/free_asset_seed_catalog.json`, schemas, evals, tests and docs | Saved in Git on `feature/production-asset-sourcing-v1`; PR open. Meshy public library bridge is injected, Gobkit CC0 manifest adapter integrated, 20 starter candidates recorded. Older CI runs failed on a literal-newline syntax issue that was repaired later; latest head has no completed CI run. Network DNS blocked direct downloads, and Blender imports are untested. Not complete. |

## Asset sourcing and next gate

- Meshy public Community Library is distinct from personal Meshy task history. The official catalogue advertises 600,000+ free models; free download quotas apply.
- Gobkit public manifest is no-auth and CC0; the runtime adapter returns neutral GLB candidates.
- 3D Valley advertises 9,581 CC0 models but needs a free account/API or OAuth connection; no authenticated connector is currently present.
- `knowledge/free_asset_seed_catalog.json` contains 20 candidate records, not downloaded binaries.
- CI failures observed on older commits were caused by literal escaped newlines in `asset_sourcing.py`; later commits repaired the file. Latest head remains without a completed green run.
- Direct downloads could not be completed because runtime DNS resolution failed. No Blender import smoke test has been run.
- Next department (Blender Execution & Automation) remains blocked until latest CI passes and representative rights-cleared GLBs are downloaded, hashed, imported and smoke-rendered.

## Reference library

- Transcript collection: Creator Reference Library file `youtube-transcripts.txt`; treat as a persistent source library for transferable storytelling analysis, not verbatim copying.
- Supermarket reference clip: previously recovered Library file `video.mp4`, 32.298933 seconds, 480x854, 29.97002997 FPS, 968 frames. The second-pass OpenCV measurements and limitations are recorded under `knowledge/reference_video_motion_analysis_supermarket_01.json` and `knowledge/reference_video_frame_audit_supermarket_01.md`.
- Earlier atmospheric and stylized 3D reference-video observations are recorded in `knowledge/reference_video_visual_grammar.md`. Distinguish prior recorded observations from fresh reinspection.

## Resume protocol

1. Read `PROJECT_MASTER_BRIEF.md`, `50_AGENT_ARCHITECTURE.md`, `DECISIONS_AND_CONSTRAINTS.md`, this registry, and the relevant department docs before changing project code.
2. Inspect PR and branch state before modifying or merging.
3. Continue from the latest committed branch; do not recreate completed work.
4. Add each new department's agent contracts, runtime, schema, evaluation fixtures, tests, documentation, and CI before calling it ready.
5. Record dependencies and real-run evidence separately from unit-test success.
6. Keep human approval gates and existing Blender production workflows intact.


## 3A import-validation automation update — 2026-12-04

The asset sourcing branch now includes a live-manifest downloader with fail-closed CC0 checks, allowlisted GLB downloads and SHA-256 provenance, plus a Blender background importer that verifies mesh/rig/action data and renders smoke PNGs. The Asset sourcing tests workflow now runs this validation and uploads a 30-day evidence artifact. These are committed automation deliverables, not proof of a passing import. This runtime has no Blender executable and outbound DNS is unavailable; wait for a green GitHub Actions `blender-import-validation` job and inspect its artifact before closing the gate. No existing `.blend` file is modified.
