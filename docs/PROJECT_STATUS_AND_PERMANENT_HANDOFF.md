# Zackdfilms — Permanent Project Status & Handoff

Last updated: 2026-12-04

This file is the durable index for completed and in-progress department work. Update it whenever a department reaches a meaningful milestone. Do not redo completed analysis; inspect the linked files and latest branch/PR state first.

## Source of truth and retention rules

- Canonical implementation and documentation live in this GitHub repository: `should0103-ux/blender-shorts-render`.
- Commit all durable agent instructions, schemas, runtime code, knowledge packs, evaluation fixtures, tests, and handoff notes to a named Git branch.
- Keep department work in reviewable PRs. A branch/PR commit is durable, but it is **not** the same as merging into the main/default branch.
- Never report a department as complete, production-ready, or permanently integrated until its code, docs, tests, and dependencies have been verified.
- Keep the original source references and provenance. Learn transferable methods; do not copy another creator's scripts or distinctive expression.
- Preserve Blender project files and existing build/render workflows.
- Human approval is required at defined approval gates, especially before production/publishing.
- "Training" in this project means durable prompts, knowledge, workflows, adapters, tests, and evaluation fixtures—not model-weight fine-tuning unless explicitly implemented and verified.

## Department register

| Department | Scope | Durable location | Current status |
|---|---|---|---|
| Topic + Script | Topic discovery, story structure, hook analysis, research/fact-checking, original script writing | PR #3; `agents/topic_discovery.md`, `agents/story_structure.md`, `agents/hook_analysis.md`, `agents/script_research.md`, `agents/original_script_writer.md`, `creator_studio/agents.py`, schemas, knowledge, evals, tests | Implemented as provider-neutral v1; PR #3 was last known open. Verify current state before further work. |
| Pre-production, Planning & Direction | Script breakdown, visual direction, asset breakdown, shot planning, continuity review | PR #4; `creator_studio/preproduction.py`, five agent instruction files, schemas, evals, tests, docs | Implemented as provider-neutral v1; PR #4 was last known open and CI passed on commit `bac3527fe03aa0c1dddd460b503f221839a01101`. Verify current state before further work. |
| Reference-video analysis | Visual grammar, camera-motion proxy, residual optical flow, cut candidates, reference audit | `knowledge/reference_video_visual_grammar.md`, `knowledge/reference_video_frame_audit_supermarket_01.md`, `knowledge/reference_video_motion_analysis_supermarket_01.json`, `tools/analyze_reference_video.py` | First and second-pass computer-vision analysis recorded. Estimates are image-space proxies, not calibrated physical camera speeds. |
| Pose / body-motion analysis | Per-person pose landmarks and temporal tracking for downstream animation guidance | `tools/analyze_reference_pose.py`, `docs/POSE_TRACKING_SETUP.md`, pose-related tests and runtime contract | Adapter implementation is not yet validated on the reference clip. Actual inference requires installing a compatible runtime and model weights, then verifying outputs on the 968-frame clip. Do not claim verified joint tracks yet. |
| Production Asset Sourcing & Intake v1 | Search reusable free 3D models, assess licences/technical fit, maintain provenance and seed catalogues | PR #6; `creator_studio/asset_sourcing.py`, `creator_studio/catalog_adapters.py`, `knowledge/free_asset_seed_catalog.json`, docs, schemas, evals, tests | Saved on `feature/production-asset-sourcing-v1`; PR #6 open. Meshy public community library is represented by an injected browser/search bridge; Gobkit no-auth CC0 manifest adapter and 20-entry starter catalogue committed; Poly Haven, Sketchfab and GitHub metadata adapters present. Earlier CI runs failed on a literal-escaped-newline SyntaxError in an older commit; source was repaired later, but latest head has no completed CI run. Direct model downloads failed because runtime DNS resolution was unavailable; no Blender import smoke test has run. Not complete/operationally verified. |

## Production asset sourcing — latest verified boundary

- Meshy's public Community Library advertises 600,000+ free models. Its public page is separate from the connected `list_tasks` account-history tool. Free-tier download quotas apply; community model terms are CC0 for rights the publisher holds, not a clearance of third-party characters/brands.
- Gobkit exposes a public no-auth free manifest. The committed adapter only admits GLB candidates from the neutral character, animal and environment packs, with CC0 metadata.
- 3D Valley advertises a 9,581-model CC0 library with free search/download through a free-account REST/MCP connection; no authenticated connector is available in this runtime.
- The committed 20-entry `knowledge/free_asset_seed_catalog.json` contains Gobkit environment/animal models and Sketchfab retail-scene/prop leads. Sketchfab item pages show CC Attribution labels, but exact licence versions/download authentication remain to be verified.
- Runtime DNS resolution failed during direct-download attempts. The manifest stores source URLs; it is not evidence of downloaded binary files.
- Latest PR #6 branch source has the earlier escaped-newline syntax error repaired. Two earlier workflow runs failed on older commits; no completed CI run exists for the latest branch head. No Blender import smoke test has run.
- Do not begin the next Blender execution/automation department until the latest CI is green, selected assets are actually downloaded with hashes/provenance, and representative imports pass in Blender.

## Reference library

- Transcript collection: `youtube-transcripts.txt`, saved in the user's Creator Reference Library. It contains examples across explainers, strange true stories, business/brand histories, suspense, disasters, and documentary narratives. Reuse it as a research/style-analysis reference; do not ask the user to upload it again unless it is genuinely inaccessible.
- Supermarket reference clip: recovered from the user's Library as `video.mp4`; 32.298933 seconds, 480×854, 29.97002997 FPS, 968 frames. It is the previously uploaded Library clip, not independently confirmed byte-identical to the Gmail attachment.
- Earlier reference observations for atmospheric clips and stylized 3D sequences are recorded in `knowledge/reference_video_visual_grammar.md`. Distinguish recorded observations from any new frame audit.

## Reference motion analysis — verified scope and limits

- Sparse Lucas–Kanade feature tracking with RANSAC partial-affine estimation was run across 967 adjacent frame pairs; 809 passed the recorded confidence gate.
- Accepted-pair median absolute translation: 3.54 source px/frame horizontally and 4.09 vertically; 90th percentiles: 16.44 and 25.01 source px/frame.
- Median absolute rotation estimate: 0.111 degrees/frame; 90th percentile: 0.683.
- Median absolute scale change: 0.77%/frame; 90th percentile: 4.97%.
- Dense Farneback residual flow sampled around 10 Hz after subtracting global affine motion; median p90 residual 5.61 analysis px/frame, p90 of p90 values 20.62.
- Candidate discontinuities: frames 442 (14.748s), 666 (22.222s), 674 (22.489s), 677 (22.589s), 768 (25.626s), 775 (25.859s). Treat as candidates requiring visual confirmation.
- Global affine motion is only an image-motion/camera proxy and can be contaminated by foreground features. Residual flow mixes subjects, props, parallax, occlusion, overlays, and lighting changes. Neither provides semantic person/joint tracking or world-space speed.

## Workflow for every new department

1. Read this file and the canonical master brief / architecture / decisions documents before starting.
2. Inspect current repository branches, PRs, tests, and existing knowledge to avoid duplicate work.
3. Define scope, inputs/outputs, approval gates, provider/runtime dependencies, and measurable acceptance tests.
4. Implement agent instructions, runtime orchestration, schemas, knowledge assets, eval fixtures, tests, and documentation together.
5. Run tests and relevant end-to-end validation; record exact commit SHA and CI result.
6. Add/update this register with files, limitations, dependencies, test evidence, branch and PR links.
7. Keep the PR reviewable. Do not merge or publish without the required authorization.
8. In future sessions, resume from this register and current GitHub state; never assume an old PR/branch status is still current without checking.

## Important links

- Repository: https://github.com/should0103-ux/blender-shorts-render
- Architecture PR #2: https://github.com/should0103-ux/blender-shorts-render/pull/2
- Topic + Script PR #3: https://github.com/should0103-ux/blender-shorts-render/pull/3
- Pre-production PR #4: https://github.com/should0103-ux/blender-shorts-render/pull/4
- Last recorded PR #4 CI run: https://github.com/should0103-ux/blender-shorts-render/actions/runs/47235759244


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


## Eight-video deep audit addendum — 2026-12-04

- PR #7 / branch `feature/multivideo-production-intelligence-v1` contains the eight-video production knowledge pack and department prompt/runtime updates.
- Follow-up evidence files: `knowledge/eight_video_deep_audit_addendum_2026-12-04.md` and `knowledge/eight_video_deep_audit_evidence_2026-12-04.json`.
- Second pass reviewed representative contact sheets, measured ~10 Hz image-motion proxies, histogram cut candidates, 250 ms audio RMS and mixed-track spectral features.
- Limits: no literal every-frame human audit, calibrated camera speed, source rig/animation-curve recovery, reliable ASR, source separation or exact soundtrack identification. Rough tempo estimates are not confirmed BPM.
- PR #7 was verified open/unmerged at head `9ebcfe18827937b9d5769b7eda9812a562d94aa3` before this follow-up; new evidence commits now advance that branch and require fresh CI verification.
- **Next-department gate remains closed:** Department 3A Asset Sourcing & Intake still needs latest-head green CI, rights-cleared model binaries, SHA256/provenance, representative Blender imports and a smoke render. Do not begin Blender Execution & Automation until those checks pass.


### Department 3A CI status correction — 2026-12-04

The latest Department 3A branch head `67020042ffaee10eef93601dc03f8eb902a78850` **does have a successful CI run**: [Asset sourcing tests](https://github.com/should0103-ux/blender-shorts-render/actions/runs/47242377927). PR #6 remains open/unmerged. Remaining gate items are actual rights-cleared asset binaries, SHA256/provenance manifests, representative Blender imports and a smoke render. Blender is not installed in the current execution container, and previous direct asset downloads failed DNS resolution.


## Non-Blender department training extension — 2026-12-05

A new branch, feature/non-blender-departments-training-v1, extends the existing eight-video knowledge to departments that do not need Blender execution to specify and test their workflows.

Implemented as prompts/knowledge/schema/evaluation/runtime/test scaffolding:
- Department 8 Audio & Sound Design.
- Department 10 Editing & Final Assembly (editorial timeline and EDL only).
- Department 11 Post-production QA.
- Department 12 Publishing & Distribution (draft metadata/export packaging only; no posting).
- Department 13 Performance Analytics (only with real supplied metrics).

Main artifacts: knowledge/non_blender_department_training_2026-12-05.md; five agent prompts under agents/; creator_studio/postproduction.py; schemas/non_blender_departments_outputs.json; evals/non_blender_departments_cases.json; tests/test_postproduction.py; docs/NON_BLENDER_DEPARTMENTS_V1.md; .github/workflows/postproduction-tests.yml.

Pipeline: audio cue sheet → editorial timeline → QA → publishing draft only when QA passes. Analytics is invoked only when actual metrics are supplied. No social account is accessed, no content is published/scheduled, and no final video is rendered.

Deferred at the user's request until Blender MCP is connected: Department 4 Blender execution, Department 5 rigging/animation, Department 6 camera execution, Department 7 lighting/VFX implementation, Department 9 rendering/compositing, and Department 3A actual Blender import validation. Department 3A remains a gate; the earlier CI import job produced a false-positive success despite a Blender Python NumPy import error, so it must be corrected and rerun before acceptance.

Fresh CI for this extension is pending. The branch is saved in Git; PR not yet opened at the time of this note. This is prompt/runtime/evaluation training, not model-weight fine-tuning or production deployment.

### CI verification update — 2026-12-05

PR #8 head fa3551ffa44a8119ab3811dcba675eba7d5ec6ff triggered the non-Blender department workflow and all four workflows associated with the stacked PR completed successfully:
- Non-Blender Department Tests: run 47508790062 — success.
- Pre-production Department Tests: run 47508790063 — success.
- topic-script-tests: run 47508790090 — success.
- Topic Script Department Tests: run 47508790133 — success.

The non-Blender workflow ran the new postproduction unit tests and validated the schema/evaluation JSON. These checks validate code contracts only; they do not constitute live audio mixing, rendered-master QA, social publishing, or platform analytics. PR #8 remains open and unmerged.


## Blender Skills Pack integration readiness — 2026-12-05

A focused audit of `arjun988/blender-skills` is saved at `knowledge/blender_skills_pack_integration_audit_2026-12-05.md` on branch `feature/blender-skills-integration-readiness-v1`. The upstream repository supplies 94 specialist instruction packs and 175+ reference files (README claims v1.3.0/MIT); it is not itself a Blender runtime or MCP server. The audit maps its director, realistic-style, asset, materials, rigging, animation, camera, lighting, rendering and QA workflows to Zackdfilms and records the critical mismatch between the upstream expected MCP operations and the previously inspected Bldner tool inventory. Recheck live tool schemas after reconnection and implement a capability adapter before claiming full integration. Blender-dependent departments remain deferred. No Blender scene or project file was modified, and photorealistic output has not yet been proven by a real render.


## 2026-12-05 — Blender Skills human-realism integration
- PR branch: `feature/blender-human-realism-v1`; intended to stack on the modular Blender Python toolkit branch.
- 16 human-realism/production skills from `arjun988/blender-skills` are vendored with MIT license and project instructions. Upstream snapshot audited: `904f095d8f36a6e72adaebb08d07f884a074743d`.
- Character pipeline, manifest and technical QA adapter are authored. Static checks are separate from Blender runtime/visual QA.
- Meshy balance read: 100 credits. Estimated pilot spend 33 credits; no spend made pending approval.
- Next: verify PR and CI; approve generation budget; generate an original generic adult human in T-pose; texture, rig-check, rig and create one neutral motion; download with provenance; import in Blender; capture turnarounds and animation previews; pass QA before production use.
- Do not mark human asset production complete until the GLB hash, licence/terms, Blender import, armature, motion and rendered visual review are all evidenced.


## Official Blender GitHub Actions runtime proof (2026-12-05)

- BlenderCloud is not part of the Zackdfilms production execution plan.
- GitHub Actions downloads and runs the official Blender 4.2.3 LTS Linux build on its hosted runner.
- Workflow run `47513815261` passed: actual `bpy` scene build, `.blend` save, Cycles PNG render, artifact verification and artifact upload.
- Artifact: `zackdfilms-blender-runtime-smoke` (14-day retention); contains `blender-smoke.blend`, `blender-smoke.png`, and `blender-smoke-report.json`.
- The inspected preview is a primitive blockout only. This is runtime proof, **not** a realistic human character or photorealistic quality claim.
- Human character generation, rigging, animation and close-up visual QA remain the next production tasks.



## Official Blender + MPFB2 progress (2026-12-05)

BlenderCloud is not a project dependency. Official Blender 4.2.3 LTS runs directly on GitHub Actions hosted runners. The latest successful MPFB2 workflow run is 47515270020. It fetched MPFB2 v2.0.18 at pinned commit d9648f3257a0b9712281d466245f30d656250154, generated a 19,158-vertex CC0 base mesh, generated a 1,090-bone Rigify control rig with 361 vertex groups, authored a short idle smoke action, rendered a Cycles preview and saved a .blend plus JSON report. The artifact was downloaded and visually inspected.

This validates the human base-mesh and Rigify execution path only. It does not certify photorealism, clothing/hair, detailed skin textures, or production animation. The next tasks are free/licence-verified MPFB asset packs, face/skin lookdev, hair and wardrobe, pose/deformation QA, and a proper shot animation. Do not use paid APIs, subscriptions, generation credits, or cloud rendering.


## Photoreal human first-pass build (2026-12-05)
The exact upstream Character Artist skill and related Blender Skills were applied alongside Blender Studio realistic-human research and MPFB2's official scripting APIs. A detailed production script and GitHub Actions workflow now download official Blender 4.2.3 LTS, pinned MPFB2, and the official 267 MB MakeHuman system asset pack (core assets CC0), then create and render a fictional adult human. Run `47516447744` passed. Output includes a 19,158-vertex base mesh, 1,090-bone Rigify control rig, 363 vertex groups, CC0 eyes/eyebrows/eyelashes/teeth/hair/clothes/shoes, enhanced SSS skin, Cycles 1024×1536 PNG, .blend, JSON report and idle QA action. Artifact `zackdfilms-photoreal-human-v1` was downloaded and visually inspected. This is a first-pass dressed human render, not final photorealistic approval. Detailed face sculpt/expression shapes, close-up skin detail, bespoke hair, wardrobe fit, pose deformation and final QA remain the next gates. Research note: `knowledge/photoreal_human_skill_research_2026-12-05.md`.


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
