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
| 3. Blender Asset & Scene Production | Asset specification, character build planning, environment/prop planning, materials/lookdev, scene assembly validation | `feature/blender-asset-scene-production-v1` | [PR #5](https://github.com/should0103-ux/blender-shorts-render/pull/5) | Initial plan-only implementation; no Blender execution or real asset creation yet |
| 3A. Production Asset Sourcing & Intake | Discover reusable models, review rights, inspect technical quality, match visual style, preserve provenance | `feature/production-asset-sourcing-v1` | [PR #6](https://github.com/should0103-ux/blender-shorts-render/pull/6) | Meshy public community catalogue (600,000+ advertised free models) supported through injected browser/search provider and safe result normalizer; Gobkit's public CC0 manifest adapter added; Poly Haven, Sketchfab metadata and GitHub repo-search adapters implemented; personal Meshy task history separated from public library; two older CI runs failed on a literal-escaped-newline SyntaxError in an earlier commit; that source file was repaired afterward, but the latest head has no completed CI run; downloads and Blender import pending |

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


## Department 3A — Production Asset Sourcing & Intake

Specialists:
- Asset Scout
- Asset License Reviewer
- Model Technical Inspector
- Visual Asset Matcher
- Asset Intake Curator

Key assets:
- agents/asset_scout.md
- agents/asset_license_reviewer.md
- agents/model_technical_inspector.md
- agents/visual_asset_matcher.md
- agents/asset_intake_curator.md
- creator_studio/asset_sourcing.py
- creator_studio/catalog_adapters.py
- docs/ASSET_CATALOG_ADAPTERS.md
- knowledge/free_asset_seed_catalog.json
- schemas/asset_sourcing_outputs.json
- evals/asset_sourcing_cases.json
- tests/test_asset_sourcing.py
- docs/PRODUCTION_ASSET_SOURCING_V1.md
- .github/workflows/asset-sourcing-tests.yml

Source policy:
- Pixabay 3D models, Poly Haven, Sketchfab, GitHub, Kenney, Quaternius, Poly Pizza and existing Meshy assets are candidate sources.
- Exact asset-level licence and download evidence are required. GitHub repository code licences do not automatically cover model files.
- Monetized-video use blocks NC licences; attribution is recorded where required; Pixabay raw files are not redistributed standalone.
- Meshy's public Community Library advertises 600,000+ free community models; actual item search is supported through an injected browser/search provider and safe result normalizer. The connected list_tasks action is only the user's personal task history, not the public library. No new generation is started and no credits are spent by discovery.

Execution boundary:
- Current implementation calls read-only Gobkit, Poly Haven, Sketchfab and GitHub repository-search adapters by default. Meshy community listings are normalized through an injected browser/search provider; personal Meshy tasks remain separate. Gobkit supplies a public no-auth CC0 manifest with direct GLB candidate URLs. A 20-entry seed candidate manifest is committed, including environment props, rigged animal models and five retail scene/prop leads. The six account task records returned by list_tasks were not the public catalogue and must not be counted as such. Pixabay remains manual item-page discovery because no supported 3D catalogue API was verified. No asset binaries have been downloaded/imported in this runtime because outbound DNS resolution failed during direct-download attempts; the 20-entry manifest stores exact source-page links and CC0 metadata for Gobkit items plus unverified attribution-only Sketchfab leads, not local model files. No Meshy generation has been submitted, and no Blender import test has run.
- Eligible candidates still require human selection, verified download, provenance manifest and Blender import smoke test.
- Existing .blend files remain untouched.
- Asset Sourcing PR #6: fixed the undefined licence-marker constant, separated NC and ND checks, hardened catalogue failure handling, and added Meshy community normalizer tests. GitHub returned no push or pull_request run for head 1fba6f3337221ecc263476581ffca299060faad4; CI remains unverified. Local test execution could not run because the container could not resolve github.com. Committed tests do not equal passing CI.


## Multi-video Production Intelligence — 2026-12-04

- New branch: feature/multivideo-production-intelligence-v1 (based on Department 3A branch; PR pending).
- Analysed all eight uploaded MP4s: cats macro explainer, armored executive car, Thanos argument explainer, upright-walking dog story, morgue-light mystery, possible-Picasso inheritance story, supermarket reference, and gaming memorial story.
- Durable knowledge: knowledge/multi_video_production_intelligence_2026-12-04.md; measured metadata/audio/motion evidence: knowledge/multi_video_production_evidence_2026-12-04.json; evaluation fixtures: evals/multi_video_production_intelligence_cases.json.
- Updated all 20 specialist prompts across Topic + Script, Pre-production, Blender Asset & Scene Production, and Asset Sourcing & Intake with role-specific use of the new reference knowledge and evidence discipline.
- Runtime wiring: Topic + Script loads the multi-video pack into reference_knowledge; Pre-production injects only explicitly selected reference IDs and selected clip evidence; Blender Asset & Scene Production and Asset Sourcing & Intake append the shared pack to specialist instructions.
- Added tests in tests/test_preproduction.py for selected multi-video evidence and unknown IDs.
- Evidence limits: optical-flow is an image-motion proxy, not physical camera speed; sampled frames are not every-frame pose/rig analysis; audio RMS/spectral metrics do not identify music, BPM, voice or SFX. No source project, audio stems or model-weight fine-tuning were available.
- Verification: latest PR head d8d736be14ab78f62c830b3fd264f040663d1b37 passed full unit tests and asset-sourcing tests; subsequent CI dependency fix is verified on cb9142992fffcfab07583e17cd5d878113660e7a. Sound listening, source-project reconstruction, Blender rendering and weight fine-tuning remain unverified.
- Next gate: continue with a listening-based audio pass and denser per-shot/frame analysis; do not mark source audio or physical camera speed as validated.


### Verification update — 2026-12-04

- PR #7: https://github.com/should0103-ux/blender-shorts-render/pull/7 (open, unmerged; base feature/production-asset-sourcing-v1).
- Latest verified head: cb9142992fffcfab07583e17cd5d878113660e7a.
- Pre-production / full unit-test workflow: run 47363330417 — success.
- Topic + Script full unit-test workflow: run 47363330509 — success.
- Topic Script agent workflow: run 47363330612 — success.
- Asset sourcing test workflow: run 47363330446 — success.
- CI follow-up fixes: corrected the FakeModel test fixture and added OpenCV dependencies to the Topic + Script full-suite workflow after it exposed a pre-existing missing test dependency.
- CI validates repository unit tests and JSON assets only. It does not constitute real-media audio listening, Blender rendering, camera-ground-truth recovery, model-weight fine-tuning or production publishing validation.


## Eight-video second-pass audit update — 2026-12-04

The multi-video intelligence branch now includes a deeper follow-up audit and structured measurement file:
- `knowledge/eight_video_deep_audit_addendum_2026-12-04.md`
- `knowledge/eight_video_deep_audit_evidence_2026-12-04.json`

This adds sampled visual progression by clip, motion-proxy statistics, histogram cut candidates, mixed-audio RMS/spectral measurements and role-specific department actions. It does not claim literal every-frame inspection, calibrated camera speed, source rig/curve recovery, exact music/BPM/SFX identification or model-weight fine-tuning. Re-run CI on the new branch head before calling this follow-up verified. Next department remains gated by completion of Department 3A asset binaries/provenance and Blender import smoke tests.


### Department 3A CI update — 2026-12-04

PR #6 latest head `67020042ffaee10eef93601dc03f8eb902a78850` passed CI ([run 47242377927](https://github.com/should0103-ux/blender-shorts-render/actions/runs/47242377927)). Do not mark the department complete yet: rights-cleared model binaries, file hashes/provenance, Blender import tests and smoke render are still missing.


## Non-Blender department training extension — 2026-12-05

Branch: feature/non-blender-departments-training-v1 (based on PR #7 head a2e58a56d0f6c0b5885679357a18fab9fecc2e6f).

Departments added with role prompts, shared eight-video knowledge, schema/evaluation fixtures, provider-neutral orchestration and tests:
- Department 8 — Audio & Sound Design
- Department 10 — Editing & Final Assembly (timeline/edit decision list only; no final rendering)
- Department 11 — Post-production QA
- Department 12 — Publishing & Distribution (metadata/export package only; no publishing)
- Department 13 — Performance Analytics (requires actual platform metrics)

Key files: knowledge/non_blender_department_training_2026-12-05.md; agents/audio_sound_design.md; agents/editorial_assembly.md; agents/postproduction_qa.md; agents/publishing_distribution.md; agents/performance_analytics.md; creator_studio/postproduction.py; schemas/non_blender_departments_outputs.json; evals/non_blender_departments_cases.json; tests/test_postproduction.py; docs/NON_BLENDER_DEPARTMENTS_V1.md; .github/workflows/postproduction-tests.yml.

Runtime contract: audio plan → edit timeline → QA → publishing draft only if QA passes. Analytics runs only when actual metrics are supplied. Publishing is hard-gated to publish_authorized=false and human approval.

Deferred by user request until Blender MCP is operational (and the 3A gate is satisfied where applicable): Department 4 Blender execution, Department 5 rigging/animation, Department 6 camera execution, Department 7 lighting/VFX implementation, Department 9 rendering/compositing, and Department 3A actual Blender import validation. Their existing eight-video lessons remain knowledge-only, not operational completion.

CI status: pending fresh workflow execution on this branch head. PR status: not yet created at this registry update. No model-weight fine-tuning, Blender execution, final video rendering, or publishing is claimed.

### CI verification update — 2026-12-05

PR #8 head fa3551ffa44a8119ab3811dcba675eba7d5ec6ff triggered the non-Blender department workflow and all four workflows associated with the stacked PR completed successfully:
- Non-Blender Department Tests: run 47508790062 — success.
- Pre-production Department Tests: run 47508790063 — success.
- topic-script-tests: run 47508790090 — success.
- Topic Script Department Tests: run 47508790133 — success.

The non-Blender workflow ran the new postproduction unit tests and validated the schema/evaluation JSON. These checks validate code contracts only; they do not constitute live audio mixing, rendered-master QA, social publishing, or platform analytics. PR #8 remains open and unmerged.


## Blender Skills Pack Integration Study — 2026-12-05

- Upstream `arjun988/blender-skills` reviewed at snapshot `904f095d8f36a6e72adaebb08d07f884a074743d` (README advertises v1.3.0, 94 skills, 175+ references, MIT).
- Durable audit and integration plan: `knowledge/blender_skills_pack_integration_audit_2026-12-05.md` on branch `feature/blender-skills-integration-readiness-v1`.
- Key finding: this is an agent skill/knowledge pack, not a standalone Blender MCP server. It expects BlenderMCP execution capabilities, including arbitrary `bpy` execution and screenshot comparison. The previously inspected Bldner tool inventory did not expose a general Python execution or general asset-import operation; the live catalog must be rechecked after reconnection.
- Photorealism/animation are well-covered at the instruction level, but no production claim is made until representative asset, rig, motion, camera, render, save/reopen and QA tests pass in Blender.
- Blender-dependent departments remain deferred per user instruction. No existing `.blend` file was touched.


## Blender Skills human-realism integration (2026-12-05)
- Curated 16 upstream MIT specialist skills vendored under `.claude/skills/`, with license retained at `third_party/blender-skills/LICENSE`.
- Added a human-character production specialist, skill-loading instructions, manifest and technical QA adapter.
- This is a project-level skill installation, not an installation into Blender or a claim that all 94 upstream skills were copied.
- Meshy balance check returned 100 credits. Proposed adult-character generation/texture/rig-check/rig/one-animation path estimates 33 credits; no credits spent pending explicit spend approval.
- Blender runtime import, rig, animation and visual QA remain pending live Blender access and generated asset.


## Official Blender GitHub Actions runtime proof (2026-12-05)

- BlenderCloud is not part of the Zackdfilms production execution plan.
- GitHub Actions downloads and runs the official Blender 4.2.3 LTS Linux build on its hosted runner.
- Workflow run `47513815261` passed: actual `bpy` scene build, `.blend` save, Cycles PNG render, artifact verification and artifact upload.
- Artifact: `zackdfilms-blender-runtime-smoke` (14-day retention); contains `blender-smoke.blend`, `blender-smoke.png`, and `blender-smoke-report.json`.
- The inspected preview is a primitive blockout only. This is runtime proof, **not** a realistic human character or photorealistic quality claim.
- Human character generation, rigging, animation and close-up visual QA remain the next production tasks.



## Verified human-generation runtime (2026-12-05)

Department 3 has a validated free human-generation runtime in GitHub Actions: official Blender 4.2.3 LTS + MPFB2 v2.0.18 (pinned upstream commit d9648f3257a0b9712281d466245f30d656250154) + Rigify. Latest successful run 47515270020 generated a 19,158-vertex CC0 base mesh, a 1,090-bone Rigify control rig, 361 vertex groups, an idle smoke action, Cycles PNG, .blend and JSON report. This is a runtime integration gate pass, not photorealistic or production-animation approval. Free/licence-verified textures, eyes, hair and clothing plus detailed QA remain pending.


## Human character production runtime milestone (2026-12-05)
Department 3 has now generated and rendered a dressed adult human with official Blender 4.2.3 LTS in GitHub Actions. Successful workflow `47516447744`; MPFB2 v2.0.18 pinned, CC0 system assets, enhanced SSS skin, eyes/eyebrows/eyelashes/teeth/hair/clothes/shoes, Rigify control rig (1,090 bones), 363 vertex groups, Cycles 1024×1536 PNG and saved .blend. This passes first-pass character assembly/render gate only; final photorealism, facial sculpt, bespoke groom, deformation and wardrobe QA remain pending. No paid credits or BlenderCloud used.


## Reusable Blender production workflow and department training — 2026-12-05

- Successful character build is the verified baseline: Blender 4.2.3 LTS, MPFB2 2.0.18 pinned at d9648f3257a0b9712281d466245f30d656250154, official MakeHuman system assets (CC0 core pack), Rigify and Cycles CPU. Evidence: GitHub Actions run 47516447744 and artifact inspected in the conversation.
- Reusable workflow: .github/workflows/photoreal-human-production.yml. It now supports workflow_call and workflow_dispatch, and caches the pinned Blender distribution, MPFB2 extension archive and installed extension, and CC0 asset pack. Cache eviction is possible; pinned-source reinstall is the fallback. This avoids repeated setup when the cache is available, not a permanent guarantee that setup will never be needed.
- The build still runs the detailed script blender/photoreal_human_production.py and produces a new .blend, PNG and JSON report in a fresh CI workspace. Existing user .blend files are not modified. GitHub Actions artifacts expire after 14 days; repository scripts/configuration are durable.
- Added knowledge/blender_production_workflow_intelligence_2026-12-05.md, based on the real build, Blender Skills and production QA principles. Department 3 runtime now injects this pack into all five planning specialists.
- Added Blender execution, rigging/animation, camera, lighting/VFX and rendering/compositing specialist prompts for Departments 4, 5, 6, 7 and 9, plus evals/blender_department_workflow_cases.json.
- The training is persistent agent instruction/knowledge/evaluation updates, not model-weight fine-tuning. Departments 4–7 and 9 have specialist contracts and reusable procedures, but their separate runtime adapters and end-to-end production validation remain outstanding. Department 3 remains plan-only until an approved Blender execution adapter is wired.
- Free-only baseline retained: no BlenderCloud, Meshy, paid APIs, subscriptions, generation credits or metered cloud rendering. Local Blender or pinned free GitHub Actions execution only; note GitHub Actions availability/cache are subject to platform limits.
- Latest cache-workflow change must pass its own Actions run before this workflow update is accepted. Do not claim the new cache restore path has been validated until that run completes successfully.


## Full-body character correction and animation training — 2026-12-05

- User identified that the first human presentation did not show complete feet. This is treated as a release-blocking QA issue, not dismissed as cosmetic.
- Updated blender/photoreal_human_production.py: require bilateral thigh, shin and foot rig bones (toe bones reported); require the footwear asset; solve camera distance from all character mesh bounds using the final portrait aspect so head and both soles fit with margins.
- Added blender/zackdfilms_motion_qa.py, a read-only Blender 4.2-compatible independent rig/feet audit. The production workflow reopens the saved .blend and runs this audit before accepting the artifact.
- Added the MIT-licensed EL4CTEO/blender-skills reference subset under third_party/el4cteo-blender-skills: animation, character rigging, clothing, hair grooming, asset QA, retarget.py and loop_check.py, with upstream MIT licence preserved.
- Important compatibility boundary: EL4CTEO currently targets Blender 5.2+ and its retarget/loop scripts use the 5.x slotted Action/channelbag API. They are vendored as references, not executed on our pinned Blender 4.2.3 runtime. Any port or baseline upgrade needs its own real Blender regression validation.
- Added knowledge/animation_motion_department_training_2026-12-05.md and evals/animation_motion_department_cases.json. Updated Department 3 character planner, scene validator and Department 5 rigging/animation specialist with mandatory full-body, foot-contact, mocap-cleanup and pose-sweep requirements.
- Motion strategy: Blender-authored blocking and IK foot-lock are the free baseline. Mocap is optional input only after rights/consent and export compatibility checks; raw phone-video mocap is not guaranteed realistic. No paid add-ons, credit services or cloud motion dependency.
- Current validation status: previous human build run 47516447744 remains successful for its earlier script. The newly changed lower-body checks, full-body camera and independent reopen QA require a fresh successful Blender Actions run plus visual inspection before the missing-feet issue can be marked fixed. No polished walk cycle or mocap retarget has been executed/approved yet.


### CI repair follow-up — 2026-12-05
- Fixed a real builder defect: bilateral foot-geometry QA referenced the character height/center before those bounds had been calculated. Bounds are now computed immediately after Rigify generation and before the foot vertex checks.
- Replaced the brittle filesystem-only MPFB2 extension directory assertion with an actual Blender 4.2 extension enable/import smoke test.
- Extended independent reopen QA to evaluate the generated breathing-idle action seam over frames 1–49, and made the workflow fail if the loop audit does not pass.
- Latest verification triggered by commit 8d95d34f2137c50fd3e83e67a2321dddf9bfa4ba: photoreal-human run 47519494791; human static validation 47519494787; MPFB2 runtime 47519494786; Blender 4.2.3 smoke 47519494887; free human runtime 47519494836. All were queued when recorded. Do not mark the gate complete until results and image artifacts are inspected.
- The EL4CTEO skills remain vendored knowledge/reference only; no 3D Animator or BlenderCloud connector is part of the production path. No polished walk-cycle or mocap-retarget pass has yet been validated.

## Verification follow-up — 2026-12-05 (continued)

### Department 3A live asset import
- Official Blender 4.2.3 LTS downloaded three live Gobkit CC0 GLBs and recorded exact source URLs, licence evidence, file sizes and SHA-256 in artifact 15931874359 (run 47519564516).
- Import evidence: TreeHigh_001 = 3 meshes; Corgi = 3 meshes + 1 armature + 4 actions; Cashier = 2 meshes + 1 armature + 7 actions. Both unit-test jobs and the Blender import/render job succeeded.
- First smoke renders were visually too small in frame. A normalized-scale camera/framing gate was added, with projected-bounds assertions and standard-library regression tests. The source was syntax-corrected in commit f3102120a97508ca7cb3c8071045fdee2f18c72c. New asset workflow runs are queued; the improved smoke images still require visual inspection. Therefore Department 3A's binary/import/provenance gate passed, while visual acceptance remains pending.
- The stacked Topic Script workflow exposed a missing OpenCV dependency in run 47520195126. The workflow now installs NumPy and OpenCV before running the full test suite; revalidation is queued.

### Human model and Blender execution
- A new official Blender 4.2.3 scene-builder smoke run passed: run 47520481283; artifact 15932791824. This verifies the base Blender executable, scene-builder invocation, .blend save, PNG render and artifact upload, not a full human production scene.
- The fresh human build downloaded Blender, imported MPFB2 and downloaded the CC0 assets, but its first new run failed at the character script due to a literal escaped newline in the report dictionary. Fixed in commit b888c5b39a489018e961830f84db0f81ea8cdf9c.
- The current human head also adds explicit paired procedural sneakers parented to the left/right Rigify foot bones; the independent loop audit now fails on pose, translation-velocity or angular-velocity discontinuities and writes JSON directly to a file.
- Fresh human Blender build and static checks on the corrected head are queued. No claim is made that the corrected shoes, full-body render or face close-up have passed until the new artifact is inspected.
- No polished walk cycle, foot-lock locomotion playback, pose/deformation sweep or film-VFX photorealism approval is complete.

### Current release gate
- BlenderCloud/3D Animator remains excluded. Free Blender 4.2.3 + GitHub Actions is the validation route.
- PRs remain open and unmerged. Human approval is still required for merge and production publishing.

## Visual footwear review correction — 2026-12-05

- The first corrected MPFB2 build run 47520987171 passed code-level bilateral foot geometry, shoe geometry, camera bounds and breathing-loop seam QA. Artifact 15932922647 contains the .blend, full-body PNG, face close-up and JSON reports.
- Manual image review then found the shoe meshes were still occluded by the trouser cuffs in the full-body render. Therefore that artifact is not accepted as proof of visibly complete footwear, despite the geometry counts and ray-independent checks.
- Root cause also included Rigify WGT control meshes being included in camera framing, making the character unnecessarily small in frame. The production camera now excludes WGT control meshes and other non-rendering objects.
- Updated paired sneakers: larger width/length/height, forward toe cap, brighter outsole and parenting to left/right DEF foot bones. Added camera-ray visibility checks for both shoes and a dedicated 640×640 footwear close-up render.
- The workflow now requires the foot-close-up file and both shoe-visibility checks to pass before accepting the human artifact. Regression tests cover the visibility gate and new output.
- Latest corrected human source/workflow is pending a fresh Blender build and visual inspection. Do not claim final feet/character approval until the new render visibly shows both shoes and the face/body/feet images are reviewed.

## Trouser and footwear visibility gate — 2026-12-05

- The latest full-body render revealed that the custom shoe meshes were still hidden by the long trouser hems. A camera-ray test correctly failed both sides; the model was not accepted.
- The current builder adds a tapered lower-hem raise to the MPFB casual-suit trousers (minimum 10 lower-leg vertices, max raise 7.5% of body height) before fitting the shoes. This is recorded in the production report and asserted in CI.
- Shoes remain fitted to the actual base-mesh foot bounds and are weighted to each Rigify DEF foot group through Armature modifiers, preserving world-space placement while following future foot animation.
- A dedicated footwear close-up render and bilateral camera-ray visibility checks are mandatory outputs. The workflow also checks the production report, full-body PNG, face PNG, footwear PNG and .blend immediately after Blender returns.
- Latest human code head da1a966d47bc953523e6927bef99be9b94ef3d47 passed static contracts; fresh Blender render and visual approval are still pending.

## Department 3A representative CC0 asset gate — PASS — 2026-12-05

- Official Blender 4.2.3 LTS asset import workflow run 47524066745 completed successfully. Three live Gobkit CC0 GLBs were downloaded; exact source URLs, licence evidence, file sizes and SHA-256 were recorded; all three imported and produced Workbench geometry-only smoke PNGs. Artifact 15934381790 (30-day retention).
- TreeHigh_001: 36 vertices / 34 polygons; Corgi: 513 vertices / 508 polygons, 1 armature + 4 actions; Cashier: 5,893 vertices / 2,328 polygons, 1 armature + 7 actions.
- All three images were visually inspected. The samples are deliberately low-poly validation fixtures; this proves the binary/provenance/import/rig-action path, not final production asset fidelity or material/lookdev quality.
- The smoke test uses Blender Workbench solid rendering and actual RGB pixel coverage, because source GLB material/EEVEE alpha behavior was not a reliable geometry visibility signal.
- Department 3A representative import/provenance gate is passed. Per-project asset rights and visual suitability review remains mandatory for each chosen asset.

## Foot-bone-aligned footwear and CI efficiency — 2026-12-05

- Visual inspection of artifact 15935020517 found that the shoes could pass a camera-ray test yet still be detached from the feet. The previous ray test proved visibility, not anatomical alignment.
- The current shoe fitter uses each Rigify DEF-foot bone's world-space head/tail midpoint and axis, orients the shoe toe along that axis, and constrains each shoe to the matching foot bone with an explicit Child Of inverse matrix.
- Per-side shoe fit diagnostics record the foot-bone midpoint, shoe origin, axis and horizontal alignment error. CI requires each horizontal error below 5 cm, bilateral shoe ray visibility, the footwear close-up, and the trouser-hem adjustment.
- The trouser-hem QA threshold is calibrated to the measured 6.09 cm adjustment in the verified build; it now requires at least 5 cm plus at least 10 moved vertices.
- The full photoreal-human workflow no longer runs twice on push and pull_request events. It runs on the PR event or manual dispatch to conserve GitHub Actions usage. The separate Blender 4.2.3 runtime smoke and other lightweight contracts remain.
- Latest source code has passed static contracts; the new bone-aligned MPFB2/Cycles render is pending. Previous detached-shoe artifact is not accepted as final.
