# Blender Python Toolkit v0.2 — execution plan and proof status

## Implemented in this branch
- Modular package with shared helpers, procedural blockout geometry, Principled materials, verified local asset intake, transform animation helpers, basic humanoid skeleton template, camera paths, lighting/world setup, render profiles, technical QA and staged orchestration.
- Blender background entrypoint and example shot configuration.
- Static contract tests for source parsing, module presence, config shape, asset provenance gates and non-destructive behavior.
- GitHub Actions compiles the package and validates JSON. This is not a Blender runtime test.

## Production modules and limits
| Module | Current capability | Not yet proven / next work |
|---|---|---|
| Asset intake | Local GLB/GLTF/FBX allowlist, approved-root containment, SHA256, HTTPS source and licence-evidence metadata | Test real importers in target Blender; validate textures, armatures, scale, normals and provenance archive |
| Geometry | Measured blockout boxes and cylindrical details with bevel/weighted normals | Detailed hero-asset builders, topology budgets, procedural damage/wear, UV generation and reference measurements |
| Materials | Principled BSDF parameters and image loading with explicit color space | Full PBR map packing, channel conventions, UV validation, texture relinking and material calibration |
| Rigging | Basic humanoid skeleton template and optional automatic parent helper | Character-specific bone placement, weights, IK/FK, deformation tests, corrective shapes and face controls |
| Animation | Transform keyframes and interpolation; action curve access for legacy/layered Actions | Walk cycles, contacts, arcs, overlap, secondary motion, retargeting, pose-space QA and reference timing curves |
| Camera | Lens metadata, target aim and keyed move with average translation diagnostics | Per-frame velocity/acceleration, rotation path analysis, focal distance, start/mid/end capture and reference match |
| Lighting | Named area/point/sun/spot lights and world setup | HDRI linking, exposure calibration, volumetric/fog controls, shadow/contact QA and shot presets |
| Rendering | Preview/review/final profiles and verified still output | Frame queue, resumable jobs, multi-pass EXR, render farm and compositing integration |
| QA | Scene technical checks and JSON report | Rendered-image comparison, visual defect scoring, continuity checks and human signoff |

## Run in Blender after connection
From repository root:

    blender --background --python blender/run_zackdfilms_pipeline.py -- --config production/blender_pipeline.example.json --report output/shot_report.json

Run only in a disposable Blender scene first. The pipeline does not save or overwrite a .blend file. Render output is a separate explicit operation and refuses to overwrite an existing image path.

## Reference-video integration
The eight-video audit remains the source for measured shot timing, camera image-motion proxies, subject motion observations, asset detail priorities and cut candidates. Do not reinterpret image-plane optical flow as physical camera telemetry. The current toolkit accepts shot/camera keys as explicit config; future adapters will translate approved shot-plan timing and reference evidence into those keys. It must not infer unobserved rig curves or claim exact source-camera parameters.

## Proof levels
- **GitHub static CI:** syntax, module inventory, JSON and static safety contracts.
- **Blender runtime:** pending; requires target Blender build and live connection or a verified Blender CI runner.
- **Visual quality:** pending; requires preview/final renders, frame captures and review against the approved reference brief.
- **Photorealism:** not claimed until a representative hero asset, materials, lighting, camera and render pass a visual QA gate.
