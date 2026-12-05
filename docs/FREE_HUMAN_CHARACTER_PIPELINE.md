# Zackdfilms Free Human Character Pipeline

## Non-negotiable cost policy
- Production must not depend on Meshy, paid APIs, subscriptions, tokens, generation credits, or metered cloud rendering.
- Prefer local Blender + Python + open-source add-ons and assets with explicit commercial-use-compatible licences.
- No paid service is required for the baseline pipeline. Optional external services must never be a hard dependency.
- Never claim a character is photorealistic until it has been rendered and visually reviewed in Blender.

## Free stack
1. Blender (GPL) is the scene, sculpt, material, rig, animation and render application.
2. MPFB2 (MakeHuman community Blender add-on) can generate customizable human base meshes locally. Verify the add-on version against the installed Blender version before use.
3. MakeHuman Community is an optional standalone base-mesh authoring route. Export/import formats and licence terms must be checked per asset.
4. Rigify is distributed with Blender and provides a procedural humanoid rig workflow.
5. Blender Python (bpy) provides repeatable scene setup, material assignment, camera, lighting, animation and QA.
6. Poly Haven CC0 assets may be used for HDRIs/material textures after checking each asset's current licence metadata.
7. Blender built-in sculpting, multiresolution, retopology tools, UV tools and geometry nodes provide local refinement.

## Character production stages
- Brief: define a fictional adult character, intended shot scale, wardrobe, silhouette and required expressions. Do not base the design on a private individual.
- Base mesh: generate a neutral adult human with MPFB2 or MakeHuman. Save a new project copy.
- Shape: refine proportions and facial planes using sculpting; preserve believable asymmetry and anatomy without copying a real person's identity.
- Topology: inspect edge flow around eyes, mouth, shoulders, elbows, knees and hands. Retopologize where deformation requires it.
- UV and textures: unwrap, create/assign skin, eye, mouth, hair and clothing materials. Use physically plausible roughness/specular/normal maps where legally sourced or authored locally.
- Hair and clothing: use Blender curves/particle or geometry-node hair workflows and layered clothing meshes. Check clipping at extreme poses.
- Rig: generate a Rigify human metarig, fit it to the mesh, generate rig, bind with weights, inspect deformation.
- Animation: create a neutral idle and a short walk or gesture using keyframes and graph-editor curves. Add contact and foot-slide checks.
- Lookdev: use a neutral colour-managed setup, large soft key/fill/rim lights and a calibrated camera. Avoid overclaiming skin realism from a flat base-colour shader.
- QA: inspect front/side/three-quarter views, close-up face/hands, deformation poses, UVs, texture paths, missing assets and a rendered turntable.
- Delivery: save to a new versioned .blend path and include asset/licence manifest, render settings, validation report and screenshots.

## Free/offline guarantee
The baseline should work with locally installed Blender and locally available add-ons/assets. Initial installation may require internet, but production execution should not require a paid remote service. Pin versions and cache installers/assets where licences permit.

## Validation gates
- Gate A: Blender executable and version confirmed.
- Gate B: MPFB2 add-on enabled or MakeHuman export route tested.
- Gate C: mesh contains expected geometry and material slots; no missing external textures.
- Gate D: Rigify rig generated and bound; representative pose tests pass.
- Gate E: animation range and action names validated; no obvious foot sliding/clipping in sampled frames.
- Gate F: preview render produced and visually inspected.
- Gate G: save/reopen succeeds and all dependencies resolve.

## Current status
This document defines the free production contract. It does not claim Blender runtime execution or a finished character. Those gates remain pending until a Blender runtime is available and a preview render is inspected.


## Verified GitHub Actions runtime update (2026-12-05)

The free human pipeline now has a real headless Blender runtime path:
- Official Blender 4.2.3 LTS is downloaded by GitHub Actions from blender.org and executed on the hosted runner. No BlenderCloud, metered API, or generation credits are used.
- MPFB2 v2.0.18 is fetched from pinned upstream commit `d9648f3257a0b9712281d466245f30d656250154`, installed as a Blender extension, and invoked through its supported `HumanService` API.
- MPFB2 creates a CC0 base mesh with 19,158 vertices and 18,486 polygons.
- MPFB creates a Rigify metarig; Rigify generates a control rig with 1,090 bones. The mesh has 361 vertex groups.
- A procedural skin shader, short idle test action, Cycles preview, and versioned `.blend` are generated.
- Latest successful workflow: `47515270020`; report and artifact name: `zackdfilms-mpfb2-human-character`.
- Static validation and runtime validation both passed. The rendered preview was downloaded and visually inspected.

### Remaining gates
- The current render is a neutral base-mesh lookdev preview, not photorealistic approval.
- No MPFB skin/eye/hair/clothing asset packs have been installed yet.
- No close-up face/hand texture QA, grooming QA, clothing fit/clipping QA, weight-paint pose sweep, or polished walk cycle has passed.
- The idle action is only a smoke animation. Production motion needs shot-specific blocking and review.
- Asset packs must be individually checked for licence and downloaded only when required. MPFB source and bundled basemesh have separate code/asset licences; the base mesh is explicitly marked CC0 in its source header.


## Executed dressed-human build — 2026-12-05
- Detailed script: `blender/photoreal_human_production.py`; workflow: `.github/workflows/photoreal-human-production.yml`.
- Successful official Blender 4.2.3 LTS GitHub Actions run: `47516447744`.
- Uses MPFB2 v2.0.18 pinned to `d9648f3257a0b9712281d466245f30d656250154` and the official MakeHuman system asset pack (CC0 core assets only).
- Generated human base mesh: 19,158 vertices / 18,486 polygons; Rigify control rig: 1,090 bones; 363 weighted vertex groups.
- Equipped CC0 assets: high-poly eyes, eyebrows, eyelashes, teeth, short hair, male casual suit and shoes. Skin applied through MPFB enhanced SSS material workflow.
- Render: Cycles 1024×1536 PNG; saved .blend; JSON QA report; breathing idle smoke action.
- Artifact `zackdfilms-photoreal-human-v1` was downloaded and visually inspected.
- Research and skill mapping: `knowledge/photoreal_human_skill_research_2026-12-05.md`.

**Quality gate:** This is a successful first-pass dressed and rigged human render, not final film-VFX photorealism. Facial sculpt/shape keys, skin pore close-up, bespoke hair groom, wardrobe clipping, pose deformation sweep and final visual sign-off remain open.


### Additional face-detail QA output — 2026-12-05
- Added subtle procedural micro-normal variation to the existing MPFB skin Principled materials while preserving any prior normal input chain.
- Added a dedicated 85 mm face close-up camera and separate face-closeup PNG render to inspect skin response, eyes, brows, lashes and hairline independently of the full-body frame.
- The updated workflow now verifies both the full-body PNG and face close-up PNG, reopens the saved .blend, and runs the independent Blender 4.2 rig/feet audit.
- This is a procedural look-development improvement and an additional QA view, not a claim that pore-level skin, bespoke facial sculpting, custom groom or final film-VFX photorealism is complete. The new output awaits its fresh Actions run and visual review.


### Bilateral foot geometry gate — 2026-12-05
- Strengthened the builder beyond bone-name checks: it now counts actual lower-body mesh vertices on both sides near the ground and verifies left/right shoe geometry in the footwear mesh.
- CI fails if either side's foot geometry or paired shoe geometry is absent, even if the footwear asset file is present.
- This is still awaiting the fresh Blender runtime job and visual review; no fix is declared until the job and image inspection pass.
