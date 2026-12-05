# Blender Production Workflow Intelligence — Zackdfilms

Versioned training pack, grounded in the successful 2026-12-05 Blender 4.2.3 + MPFB2 build (GitHub Actions run 47516447744), vendored MIT Blender Skills, Blender Studio human-character research and the project's eight-video production audits.

## Verified reusable baseline
- Blender 4.2.3 LTS, pinned official Linux build.
- MPFB2 2.0.18 at commit d9648f3257a0b9712281d466245f30d656250154.
- Official MakeHuman System Asset Pack; core assets identified as CC0 in the official pack index.
- Rigify, Cycles CPU, AgX, 1024x1536 still render, 64 samples, denoising.
- Generated fictional adult human: 19,158 base vertices, 18,486 polygons, 1,090 Rigify control bones, 363 weighted vertex groups.
- Equipped eyes, brows, lashes, teeth, hair, suit and shoes; saved .blend, PNG and JSON report.
- Proven first-pass dressed/rigged character, not final film-VFX photorealism.

## Reusable build rules
1. Pin Blender, add-on commit, asset-pack URL and expected asset filenames. Never silently upgrade.
2. Cache Blender distribution, MPFB2 extension archive and CC0 asset pack. Cache is an optimization, not source of truth; on cache miss verify downloads and reconstruct from pinned sources.
3. Keep build manifest with versions, source URLs, licence evidence, SHA256 for downloaded archives and per-file output hashes.
4. Each run uses a fresh CI scene and unique output directory. Never overwrite user .blend files.
5. Install/enable MPFB2 and Rigify, verify both before scene creation; fail closed if expected API or asset is missing.
6. Save .blend before and after render; validate PNG, blend and JSON report independently.
7. Produce deterministic naming, collections, object IDs, material names and frame ranges. Record nondeterministic settings and random seeds.
8. Reuse assets only when licence, provenance, file integrity and Blender compatibility are recorded.
9. No Meshy, paid API, subscription, generation credits, metered cloud render or BlenderCloud dependency in baseline.
10. GitHub Actions cache is temporary and may be evicted; scripts/config/docs are permanent. Artifacts have finite retention.

## Character realism lessons
- Block proportions before details; inspect front, side and three-quarter silhouettes.
- Build facial planes and anatomy deliberately; use topology loops around eyelids, mouth, jaw and deformation zones.
- Separate eyes, brows, lashes, teeth, hair and clothing for controllable materials and QA.
- Skin realism requires layered response: roughness variation, subtle subsurface, normal/bump detail, plausible specular and close-up lighting. A skin preset alone is not proof of realism.
- Hair silhouette, strand breakup, hairline and specular response need dedicated review; first-pass short-hair asset is only a baseline.
- Clothing must be checked for fit, thickness, seams, folds, intersections and pose clipping.
- Rigify generation success does not prove deformation quality. Test shoulders, elbows, wrists, hips, knees, ankles, fingers and facial controls where available.
- Idle action is a smoke test only. Production animation needs contact, weight, anticipation, follow-through, foot-slide and curve review.

## Blender department operating procedures

### Department 3 — Asset & Scene Production
Translate approved shot blueprint into stable asset IDs, scene IDs, dimensions, scale conventions, collection hierarchy, dependencies, material slots, camera requirements and validation gates. Prefer reusable CC0 assets; mark placeholders honestly. Keep scene plans separate from executable scripts. Human approval before execution.

### Department 4 — Blender Execution & Automation
Use pinned Blender Python toolkit and bpy in a disposable or versioned copy. Build idempotently into dedicated collections; never clear or mutate an unknown project. Check object existence/types, units, transforms, modifiers, materials, linked dependencies and output paths. Save checkpoints and JSON logs. Stop on missing assets, unsupported operators or validation errors; do not silently improvise destructive edits.

### Department 5 — Rigging & Animation
Verify topology and deformation zones before rigging. Fit metarig to actual mesh, generate Rigify, bind weights, inspect influence heatmaps and run pose sweeps. Animate with readable blocking, spline refinement, contact and arcs; preserve timing and continuity. Report tested joints/frames and failures. No claim of production-ready rig from bone count alone.

### Department 6 — Camera Execution
Derive camera type, lens, distance, target, framing and movement from approved shot plans. Separate camera motion from subject motion. Use stable constraints/track targets, explicit keyframes and graph-editor easing; check horizon, clipping, focus and motion blur. Compare reference clips only using image-space evidence; never infer exact physical camera telemetry from compressed video.

### Department 7 — Lighting & VFX
Establish exposure and key/fill/rim hierarchy before decorative effects. Use physically plausible light size, falloff, colour and shadow softness. Separate practical lights, world illumination and emissive effects. Control volume, reflections, particles and compositing nodes with named groups and render-layer passes. Validate with clay, material and final-look previews.

### Department 9 — Rendering & Compositing
Pin engine/version, resolution, FPS, frame range, colour management, samples, denoising, passes and output format. Render a low-cost diagnostic frame before sequences. Verify missing textures, warnings, memory, frame count, alpha, colour space and output hashes. Compositing must preserve source passes and be reproducible; never label a render final until visual QA passes.

## Required evidence and gates
- Unit tests validate contracts, not Blender quality.
- Static Python compilation does not prove bpy execution.
- A headless Blender smoke test proves only tested operations.
- A rendered still proves only that specific frame and shot.
- Turntable/pose sweep plus close-up review is required for character approval.
- Report status as planned, code-tested, Blender-executed, render-verified, visually-reviewed, production-approved.
- Record observed facts separately from inference and unknowns.
- No model-weight fine-tuning is implied: this pack trains agent instructions, runtime context, test fixtures and workflows.
