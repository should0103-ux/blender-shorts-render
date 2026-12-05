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


## Multi-video production intelligence follow-up — 2026-12-04

PR #7 branch `feature/multivideo-production-intelligence-v1` now includes a second-pass visual/motion/audio audit: `knowledge/eight_video_deep_audit_addendum_2026-12-04.md` and structured evidence `knowledge/eight_video_deep_audit_evidence_2026-12-04.json`. Representative contact sheets were reviewed; motion is an image-plane proxy; audio metrics describe a mixed track only. Exact camera telemetry, animation curves, soundtrack identity, confirmed BPM and source-separated sound remain unverified. New commits require fresh CI. Department 3A remains a hard gate before Blender Execution & Automation: actual rights-cleared assets, hashes/provenance, Blender imports and smoke render are still outstanding.


### Department 3A verification correction — 2026-12-04

Latest-head CI for PR #6 passed on `67020042ffaee10eef93601dc03f8eb902a78850`: [Asset sourcing tests](https://github.com/should0103-ux/blender-shorts-render/actions/runs/47242377927). The department is still not complete: real approved asset binaries, SHA256/provenance, Blender import and smoke render remain outstanding.


## Non-Blender department training extension — 2026-12-05

Saved on branch feature/non-blender-departments-training-v1 (based on PR #7 code head a2e58a56d0f6c0b5885679357a18fab9fecc2e6f).

- Department 8 Audio & Sound Design: role prompt, eight-video training pack, cue-sheet/mix output contract.
- Department 10 Editing & Final Assembly: role prompt and timeline/edit decision-list contract only; no actual assembly/render.
- Department 11 Post-production QA: artifact-based pass/revision/block contract; missing evidence cannot pass.
- Department 12 Publishing & Distribution: metadata/export packaging only; publish_authorized is hard-required false.
- Department 13 Performance Analytics: requires real platform metrics; no invented metrics or causal claims.
- Runtime: creator_studio/postproduction.py; tests: tests/test_postproduction.py; schema/evals/docs and CI workflow added.
- CI on this new branch: pending. Provider credentials, live audio/media adapters, actual master-file QA, platform publishing and live analytics are not yet operationally verified.

User explicitly deferred Blender-dependent work until Blender MCP is connected: Department 4 execution, 5 rigging/animation, 6 camera execution, 7 lighting/VFX implementation, 9 rendering/compositing. Department 3A real import/smoke-render validation remains pending. Do not start those execution departments before the required connection/gate.

### CI verification update — 2026-12-05

PR #8 head fa3551ffa44a8119ab3811dcba675eba7d5ec6ff triggered the non-Blender department workflow and all four workflows associated with the stacked PR completed successfully:
- Non-Blender Department Tests: run 47508790062 — success.
- Pre-production Department Tests: run 47508790063 — success.
- topic-script-tests: run 47508790090 — success.
- Topic Script Department Tests: run 47508790133 — success.

The non-Blender workflow ran the new postproduction unit tests and validated the schema/evaluation JSON. These checks validate code contracts only; they do not constitute live audio mixing, rendered-master QA, social publishing, or platform analytics. PR #8 remains open and unmerged.


## Blender Skills Pack Study — 2026-12-05

- Added `knowledge/blender_skills_pack_integration_audit_2026-12-05.md` on branch `feature/blender-skills-integration-readiness-v1`.
- Reviewed upstream orchestration, realistic-style, modeling, PBR/texture, rigging, animation, camera, lighting, lookdev, rendering, QA and MCP integration references.
- This is instruction/knowledge coverage, not proof of Blender execution. The Bldner connector must be re-inspected and mapped to the upstream skill expectations after reconnection. In particular, arbitrary `bpy` execution and general asset import were not present in the previously inspected tool inventory.
- Photorealistic output remains unverified until representative scene and animation tests are rendered and reviewed.


## Blender Skills and human-character pilot (2026-12-05)
- Added 16 relevant upstream Blender Skills under `.claude/skills/` and preserved upstream MIT license/attribution.
- Added `agents/human_character_production.md`, `blender/zackdfilms/human_character.py`, and an unapproved human-character manifest example.
- Added static contract tests and a dedicated GitHub Actions workflow.
- Meshy credit balance: 100. Proposed end-to-end reference/model/texture/rig-check/rig/one-animation estimate: 33 credits. No generation or credits spent; explicit approval is required before this paid-credit pipeline.
- No human model has yet been generated/imported. No Blender rig, animation, render or photorealistic result is claimed.


## Official Blender GitHub Actions runtime proof (2026-12-05)

- BlenderCloud is not part of the Zackdfilms production execution plan.
- GitHub Actions downloads and runs the official Blender 4.2.3 LTS Linux build on its hosted runner.
- Workflow run `47513815261` passed: actual `bpy` scene build, `.blend` save, Cycles PNG render, artifact verification and artifact upload.
- Artifact: `zackdfilms-blender-runtime-smoke` (14-day retention); contains `blender-smoke.blend`, `blender-smoke.png`, and `blender-smoke-report.json`.
- The inspected preview is a primitive blockout only. This is runtime proof, **not** a realistic human character or photorealistic quality claim.
- Human character generation, rigging, animation and close-up visual QA remain the next production tasks.



## MPFB2 + Rigify runtime gate update (2026-12-05)

- Department 3 Blender runtime foundation: **passed** on official Blender 4.2.3 LTS in GitHub Actions.
- MPFB2 v2.0.18 pinned source installed as a Blender extension and executed successfully.
- Verified CC0 base mesh: 19,158 vertices / 18,486 polygons.
- Rigify generated control rig: 1,090 bones; mesh has 361 vertex groups.
- Smoke idle action, Cycles PNG, saved .blend and JSON report all generated; artifact visually inspected.
- Successful run: 47515270020. Workflow: MPFB2 Free Human Generator Runtime.
- This is base-mesh + Rigify integration proof, not photorealistic acceptance or completed animation.
- Remaining: licensed skin/eye/hair/clothing asset intake, close-up lookdev, deformation/weight-paint QA, proper animation and final visual sign-off.


## Department 3 — first dressed human runtime build (2026-12-05)
- Official Blender 4.2.3 LTS + MPFB2 + Rigify + CC0 MakeHuman system assets executed in GitHub Actions.
- Workflow run `47516447744` passed all build, render and artifact verification steps.
- Base mesh 19,158 vertices / 18,486 polygons; Rigify 1,090 bones; 363 weighted vertex groups.
- Equipped eyes, eyebrows, eyelashes, teeth, short hair, casual suit and shoes; enhanced SSS skin material.
- Cycles 1024×1536 PNG, .blend and JSON report downloaded and visually inspected.
- Status: **first-pass character asset build passed**. Photorealism final acceptance remains pending face sculpt, skin detail, custom groom, clothing/pose QA and final approval.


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


### Additional face-detail QA output — 2026-12-05
- Added subtle procedural micro-normal variation to the existing MPFB skin Principled materials while preserving any prior normal input chain.
- Added a dedicated 85 mm face close-up camera and separate face-closeup PNG render to inspect skin response, eyes, brows, lashes and hairline independently of the full-body frame.
- The updated workflow now verifies both the full-body PNG and face close-up PNG, reopens the saved .blend, and runs the independent Blender 4.2 rig/feet audit.
- This is a procedural look-development improvement and an additional QA view, not a claim that pore-level skin, bespoke facial sculpting, custom groom or final film-VFX photorealism is complete. The new output awaits its fresh Actions run and visual review.


### Bilateral foot geometry gate — 2026-12-05
- Strengthened the builder beyond bone-name checks: it now counts actual lower-body mesh vertices on both sides near the ground and verifies left/right shoe geometry in the footwear mesh.
- CI fails if either side's foot geometry or paired shoe geometry is absent, even if the footwear asset file is present.
- This is still awaiting the fresh Blender runtime job and visual review; no fix is declared until the job and image inspection pass.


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


## 50-agent roster checkpoint — 2026-12-05

- Canonical 50-role roster saved at `agents/AGENT_ROSTER_50.json` with human-readable routing/acceptance gates at `docs/50_AGENT_PRODUCTION_ROSTER.md`.
- Regression coverage at `tests/test_agent_roster.py` enforces exactly 50 unique IDs/names and required department/status fields.
- The 50 entries are role contracts, not 50 fully autonomous deployed workers. Current readiness states are explicitly recorded per role; plan-only and reference-only roles remain incomplete.
- The production route is intelligence/research → topic/script → pre-production → asset sourcing → 3D scene → character/rigging → cinematography/VFX → rendering/compositing → audio/editorial → publishing/learning.
- The current Blender human generation and animation validation gates remain separate from the roster count. A role is promoted only after its runtime adapter, tests and representative end-to-end evidence pass.


### Zackdfilms human pipeline verification — 2026-12-05 (latest head ed3b0be4fd8ea1928f3d21555b37c15688ae48ef)

- Fixed the missing `raise_trouser_hems` helper, stale footwear raycast assertion, stale trouser-hem threshold assertion, and case-insensitive agent ID lookup.
- Latest observed CI: Topic Script Department Tests, topic-script-tests, Pre-production Department Tests, Blender Department Training Contract Tests, Human Character Static Validation, Blender Toolkit Static Validation, Blender 4.2.3 Headless Runtime Smoke Test, and Free Human Character Blender Runtime all passed.
- MPFB2 Free Human Generator Runtime passed on Blender 4.2.3 LTS; generated a 19,158-vertex base mesh, 1,090-bone Rigify control rig, idle smoke action, and a 10.48 MB .blend artifact (run 47526558377; artifact 15935421578).
- The MPFB2 smoke preview is an undressed base mesh and explicitly reports no final grooming/skin close-up QA; it is a generator/runtime proof, not a production-ready hero character.
- Free Photoreal Human Blender Production run 47526558338 was still pending with no job exposed at the time of this note. Shoe visibility and dressed hero render remain unverified.
- These checks do not validate final animation, full video assembly, audio mix, final master QA, or publishing. PR #11 remains open/unmerged.


### 50-agent orchestration contract — 2026-12-05
- Added `creator_studio/orchestrator.py` with provider-neutral dispatch, strict JSON handoff validation, fail-closed dependency gates, evidence requirements, and SHA256 idempotency keys.
- Added `tests/test_orchestrator.py` for valid/invalid evidence handoffs, plan-only blocking, dependency blocking, idempotent retries, and honest readiness reporting.
- ZF-49 Workflow Orchestrator is now `implemented_contract`; this means its orchestration contract and tests exist, not that a live LLM provider is connected or 50 independent workers are deployed.
- Current registry readiness remains explicit: 50 roles registered; live provider execution still requires an injected executor; plan-only/skill-reference/partial roles cannot bypass their gates.


### Local FFmpeg final-assembly runtime — 2026-12-05
- Added `creator_studio/video_assembly.py`: approved-EDL validation, source in/out trimming, vertical 1080×1920 normalization, H.264/AAC MP4 assembly, optional supplied audio, FFmpeg/FFprobe integration path, and strict no-overwrite behavior.
- Added unit tests and a real synthetic two-shot FFmpeg integration test. GitHub Actions installs FFmpeg and verifies the assembled MP4 dimensions and non-empty output.
- This is an executable assembly capability once rendered shot files and an audio mix exist. It does not generate those inputs, synthesize narration, burn captions, or publish.


### Runtime verification update — 2026-12-05
- FFmpeg Video Assembly Runtime run 47527173387: **success**. Six tests passed, including a real FFmpeg render/concat of two synthetic shots, source-range trims, and FFprobe verification of 180×320 vertical output.
- Topic Script Department Tests run 47527173538: success.
- Pre-production Department Tests run 47527173379: success.
- Topic Script full suite run 47527173393: success.
- Blender Toolkit Static Validation run 47527173367: success.
- Human Character Static Validation run 47527173362: success.
- Blender Department Training Contract Tests run 47527173446: success.
- MPFB2 generator, Free Human Character runtime, Blender 4.2.3 runtime, and full photoreal build were still running/queued at the time of this update; their output artifacts and visual acceptance remain pending.


### Audio mixing runtime — 2026-12-05
- Added `creator_studio/audio_mix.py` for supplied voice/music/SFX/ambience stems: per-stem gain and delay, resampling, summed mix, peak limiting, AAC export, rights/approval gate, and no-overwrite behavior.
- Added unit tests plus a real FFmpeg synthetic voice/music integration test; FFprobe verifies AAC at 48 kHz. The FFmpeg workflow now runs both video assembly and audio-mix integration suites.
- This is an audio post-production execution adapter for user-supplied/rights-cleared stems. It does not generate narration, compose music, or grant rights to any source.


### Final-master QA adapter — 2026-12-05
- Added `creator_studio/master_qa.py`: real FFprobe stream inspection for H.264 video, vertical resolution, FPS, duration and required audio codec, with evidence-backed pass/revision/block outcomes.
- Extended the FFmpeg synthetic render integration test to run the new QA gate against the generated MP4. The FFmpeg workflow now tests assembly, audio mix and final-master QA together.
- No production master has yet passed because there are no approved real story renders/audio stems assembled into a user video. Synthetic integration proves the toolchain only.


### Exact 50-role readiness accounting — 2026-12-05
- The roster now reports categories without counting policy/draft roles as executable: 50 registered; 19 with implemented runtime contracts; 7 with partial execution; 24 not-ready or restricted.
- Added regression assertions for the exact 19/7/24 split. The 19 contracts still require a supplied provider/tool executor where applicable; this is not a claim of 50 deployed autonomous workers.


### Latest integrated verification — 2026-12-05
- FFmpeg Video Assembly Runtime run 47527559699: **success** with assembly, audio mixing and FFprobe master-QA unit/integration coverage.
- Blender Toolkit Static Validation run 47527559653: success.
- Human Character Static Validation run 47527559690: success.
- Blender Department Training Contract Tests run 47527559682: success.
- Pre-production Department Tests run 47527559645: success.
- Topic Script full suite run 47527559705: success.
- Topic Script Department Tests run 47527559663: success.
- Blender 4.2.3 Headless Runtime Smoke Test run 47527559729: success.
- The latest full photoreal build (47527559650), MPFB2 generator (47527559753) and free human character runtime (47527559696) were still in progress. Their final artifacts and visual inspection are not yet approved.


### Blender planning agent readiness promotion — 2026-12-05
- Reclassified ZF-21 through ZF-25 as `implemented_contract` because their five specialist prompts, provider-injected runtime in `creator_studio/production.py`, structured output validation, tests and human-approval handoff are present.
- Their execution scope remains production planning only; they do not autonomously build meshes or execute Blender. Blender execution is a separate runtime gate.
- Updated exact roster accounting to 24 implemented contracts, 7 partial execution roles, and 19 not-ready/restricted roles. Live provider execution is still an injected dependency.


### Asset Scout execution contract promotion — 2026-12-05
- ZF-16 Asset Scout is now `implemented_contract`: the five-agent asset sourcing runtime, public catalogue adapters, candidate normalization, rights/format gates, tests and human-selection handoff are implemented.
- This agent discovers and evaluates candidates; it does not independently approve licences or download assets without human selection. Binary hash/import validation remains a separate gate.
- Exact readiness accounting is now 25 implemented contracts, 7 partial-execution roles, and 18 not-ready/restricted roles.


### Audio, captions and export QA contracts — 2026-12-05
- Added `creator_studio/voiceover.py` for supplied voice recordings: FFmpeg loudness normalization, AAC/48 kHz export and no-overwrite safeguards.
- Added `creator_studio/captions.py` for SRT generation, cue timing/overlap/length validation and no-overwrite safeguards.
- Existing `master_qa.py` supplies the machine-readable final render/export checks for H.264, vertical dimensions, frame rate, duration and audio codec.
- Promoted ZF-38 Render QA, ZF-40 Export Validator, ZF-42 Voice & Narration Editor and ZF-44 Caption & Accessibility Editor to implemented contracts. They operate on supplied media/cues; they do not synthesize speech or invent captions.
- Updated exact roster totals to 29 implemented contracts, 7 partial-execution roles and 14 not-ready/restricted roles. Provider execution and real production inputs remain required.


### Latest post-production integration verification — 2026-12-05
- FFmpeg Video Assembly Runtime run 47528407962: **success, 24 tests passed**.
- Real FFmpeg integration created a two-shot vertical MP4, verified its dimensions with FFprobe, mixed synthetic voice/music stems to AAC/48 kHz, and ran final-master QA against the generated output.
- Caption SRT generation/validation and voiceover loudness-normalization contracts also passed their unit tests.
- This confirms the local post-production toolchain; a real Zackdfilms episode still requires its own rendered shots, supplied/licensed voice and music, and approved edit/caption cues.


### Intelligence & Research runtime — 2026-12-05
- Added `creator_studio/intelligence.py` for ZF-01 Channel Scout, ZF-03 Pattern Analyst, ZF-04 Creator Brain and ZF-05 Trend Researcher.
- The four-role chain requires source references for channel/reference/trend observations, validates unique IDs and recommendation references, and blocks stale trend evidence older than 30 days relative to the supplied as-of date.
- Added tests for evidence absence, stale trends, invalid recommendations and successful four-role handoffs.
- Promoted these four roles to `implemented_contract`; ZF-02 Reference Analyst remains rights-gated until reference permissions are verified.
- Updated exact readiness totals to 33 implemented contracts, 7 partial-execution roles and 10 not-ready/restricted roles.


### Photoreal human footwear gate — PASS (2026-12-05)
- Full MPFB2/Blender production run 47528163496 succeeded; artifact 15936600558.
- Root fix: evaluate the original MPFB shoe mesh in world space and lift it above the actual cyclorama floor by a measured clearance; report records floor Z, pre-lift bottom, lift distance and post-lift bottom.
- Report confirms both left/right shoe rays hit `ZF_Clothes_shoes01`; shoe visibility is true on both sides. The run also passed independent rig/loop QA and generated full-body, face and footwear PNGs plus the saved .blend.
- Full-body and footwear close-up PNGs were visually inspected: both shoes are now visibly attached at the feet. The model remains a first-pass hero asset (clothing hem/texture cleanup and higher-detail skin/face work remain); this is not final film-VFX approval.


### Visual-production planning contracts — 2026-12-05
- Added `creator_studio/visual_departments.py` for ZF-27 Retopology, ZF-30 Cloth/Hair, ZF-33 VFX, ZF-34 Motion Graphics, ZF-35 Look Development and ZF-37 Compositing.
- Contracts validate topology/groom plans, shot-linked VFX and graphics cues, mobile-safe graphic placement, lookdev packages and compositing node/pass plans.
- Added tests for successful plan handoffs, unapproved-blueprint blocking and invalid shot references.
- Promoted all six to `implemented_contract`. Their current execution mode is explicitly plan-only; they do not claim to run retopology, cloth simulation, VFX or compositing in Blender.
- Updated readiness totals: 39 implemented contracts, 7 partial-execution roles and 4 not-ready/restricted roles.


### Publishing Manager contract — 2026-12-05
- ZF-46 Publishing Manager is now `implemented_contract`: the post-production runtime generates platform metadata/package drafts after QA passes, and tests enforce `publish_authorized=false` plus explicit human approval.
- This is a ready-to-review publishing package, not automatic publishing or scheduling. Channel credentials and explicit authorization remain outside the runtime.
- Updated readiness totals to 40 implemented contracts, 7 partial-execution roles and 3 restricted/not-ready roles.


### Performance Learning Agent — 2026-12-05
- Added `creator_studio/learning.py` for ZF-48. It requires real, source-linked platform metrics no older than 30 days and validates CTR, views, impressions and average view duration.
- Outputs one-variable experiments with a primary metric, success criterion and sample window; causal claims from observational data are rejected.
- Promoted ZF-48 to `implemented_contract`; it is dependency-gated behind ZF-47 analytics.
- Current roster totals: 41 implemented contracts, 7 partial-execution roles and 2 intentionally restricted roles (ZF-02 rights gate, ZF-50 safety/rights policy gate).


### 41-contract readiness and CI verification — 2026-12-05
- The canonical 50-role roster now records 41 implemented contracts, 7 partial-execution roles, and 2 restricted roles.
- Restricted roles are intentional: ZF-02 Reference Analyst requires verified rights/permissions for reference material; ZF-50 Safety & Rights Officer is a policy gate, not a bypassable worker.
- Full unit suite `topic-script-tests` run 47529539558: success (117 tests).
- Pre-production Department Tests run 47529539644: success.
- Topic Script Department Tests run 47529539631: success.
- Blender Department Training Contract Tests run 47529539579: success.
- Human Character Static Validation run 47529539583: success.
- Blender Toolkit Static Validation run 47529539566: success.
- FFmpeg Video Assembly Runtime run 47529539619: success.
- Blender 4.2.3 runtime smoke, MPFB2 runtime and free-human runtime were still in progress; latest photoreal full build queued. The previously inspected photoreal artifact 15936600558 passed both footwear visibility rays and produced the .blend/full-body/face/footwear images.
- The 41 implemented contracts still use injected execution providers; this is not proof of 41 separately deployed autonomous model instances. Seven roles remain partial, so final animation/render approval is not yet complete.


## 50-agent roster consistency repair — 2026-12-05

- Audited all 50 canonical agent entries against their embedded system prompts.
- Found 23 prompt/registry status mismatches (for example, roles marked `implemented_contract` whose prompt still said `planned` or `metadata_only`).
- Corrected all 23 prompt status declarations to match the canonical registry and added a regression assertion in `tests/test_agent_roster.py` so future drift fails CI.
- Current registry distribution: 41 `implemented_contract`, 2 `blender_runtime_partial`, 1 `motion_qa_only`, 4 `toolkit_partial`, 1 `rights_gated`, 1 `policy_gate`.
- The 41 implemented entries mean tested role contracts/modules, not 41 independently hosted autonomous model workers. A real executor/provider still must be configured for live multi-agent inference. ZF-02 remains rights-gated and ZF-50 remains a non-bypassable safety/policy gate.
- Latest roster repair commit: `b74669c5f17f08774d62fc3d004cf9fd05c5db98`. CI for this commit is running; do not mark the repair fully verified until all triggered checks finish.


## Repeat-run prevention and reusable production baseline — 2026-12-05

- The photoreal-human workflow now restores a pinned cache containing Blender 4.2.3, the MPFB2 extension archive, and the CC0 MakeHuman asset pack. On run 47533429504, the cache restore succeeded; Blender/MPFB2/CC0 download/install steps were skipped, and the cached MPFB2 extension was reinstalled and verified. This is direct evidence that the expensive toolchain setup is reusable.
- Added a shared Blender 4.2.3 runtime cache key (`ubuntu-22.04-zackdfilms-blender-4.2.3-runtime-v1`) to the general Blender headless smoke and free-human runtime workflows. After the first cache population, those workflows should skip the large Blender archive download. Their new workflow runs must still pass before this optimization is considered fully verified.
- Expensive photoreal builds are PR/manual-dispatch only, not duplicated on every push. Concurrency is configured not to cancel in-progress production renders. This prevents docs-only commits from intentionally triggering a second full human render; the current photoreal workflow path filter is limited to Blender/production/workflow changes.
- Keep pinned dependency versions and cache keys stable. Only invalidate the cache when the pinned Blender/MPFB2/CC0 inputs change; do not rebuild the character merely to resume another department's work.
- Durable production outputs must be attached to a versioned release/production artifact and linked from the department status record. The Git branch is the source of truth for code, tests, agent prompts, configuration and handoff; Actions artifacts are temporary (14-day retention) and must be promoted to a durable release before final approval.
- Next milestone: create a single approved production manifest (shot config, character asset version/hash, animation action, render settings, audio/caption settings, QA gates) and use it to resume/render only changed shots. This is the mechanism that prevents repeating the entire build when one shot or department changes.


## Incremental shot build manifest implementation — 2026-12-05

- Added `creator_studio/production_manifest.py`: canonical config/input hashing, per-shot input signatures, SHA-256 output integrity checks, manifest persistence, and a selector that rebuilds only new/changed/missing/corrupt shots.
- Added `tests/test_production_manifest.py` for unchanged-shot reuse, changed-shot invalidation, corrupt output detection, duplicate shot IDs, and durable manifest writing.
- Added isolated CI workflow `.github/workflows/production-manifest-tests.yml` so this subsystem can be verified without running a full Blender human build.
- This is now an implemented incremental-build foundation; it does not yet claim that every Blender scene renderer consumes the manifest. The next integration step is wiring Blender shot rendering and final assembly to the same manifest/output hashes.
- Implementation commits: `ae0341824fa16ecdd6c324906e0a545aa796be57`, `fced71975dc8828c9dc1ba9c7d6f2fd6b9ca5456`; dedicated CI workflow commit: `b326e149692cc76a74fbfea6a7df9f14c64cecdb`.

- Extended repeat-run caching to the standalone MPFB2 runtime: its pinned Blender 4.2.3 binary, MPFB2 source at commit `d9648f3257a0b9712281d466245f30d656250154`, and extension ZIP are now cached together under a versioned key. The extension is still installed/verified at runtime; only the expensive downloads/checkout are skipped on cache hits. Workflow change: `.github/workflows/mpfb2-human-runtime.yml`, commit `a6a8c802d1f74521937bba24fe9d9e5aa54e45d1`.


## Incremental CI execution gate — 2026-12-05

- The PR event path filter evaluates the whole PR diff, so docs-only commits could previously retrigger long Blender/MPFB2 renders merely because earlier PR commits touched Blender files.
- Added a lightweight per-commit change detector to the four expensive Blender workflows. Each checks only `git diff HEAD^ HEAD` and runs the heavy job only when Blender source or production configuration changed. Documentation, roster, tests, and workflow-maintenance-only commits skip the expensive build while keeping the workflow visible.
- The detector checks out the exact PR head with depth 2, so it can reliably inspect the latest commit's own changed paths. Manual dispatch remains available for an intentional full rebuild.
- This is the key protection against repeating the long character-generation process after every unrelated project update. The gate itself still needs its first successful CI validation after the workflow change.

- Incremental Production Manifest Tests passed on run `47534165285` (commit `b326e149692cc76a74fbfea6a7df9f14c64cecdb`). The new tests confirm shot reuse, changed-shot invalidation, corrupt-output rebuild, duplicate-ID rejection, and manifest persistence.


## Reusable production environment and resume efficiency — 2026-12-05

- Corrected the Blender 4.2.3 runtime cache path in `.github/workflows/free-human-character-runtime.yml` and `.github/workflows/blender-runtime-smoke.yml`.
- Both workflows now install Blender into the exact `$RUNNER_TEMP/zackdfilms-blender-4.2.3` directory that Actions caches and restores, and invoke the executable from that same path. Previously they cached `$RUNNER_TEMP/...` while installing under `$HOME/blender`, so cache hits could not reuse the installed runtime.
- The photoreal human workflow already uses the shared pinned Blender path and caches the MPFB2 source archive and CC0 MakeHuman assets. It reinstalls the extension from the cached archive and validates the actual Blender import each run; this reinstall is intentional to avoid stale extension state.
- Keep heavy production jobs path-filtered and non-cancelling. Documentation-only changes should not trigger a full human render. Continue using artifact reports, hashes and acceptance gates rather than treating cache hits as proof of a valid toolchain.
- Latest cache-path fix commits: `ac364d1d7ca60902c98a339c7babc0421b811b74` and `d38652ca3d30fb61216ae0e24d36a7709875a539`. Fresh workflow execution is required before marking the fix runtime-verified.
