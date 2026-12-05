# Photoreal Human Skill Research and Integration — 2026-12-05

## User-specified upstream skill
- Repository: https://github.com/arjun988/blender-skills
- Exact skill: `.claude/skills/character-artist/SKILL.md`
- Upstream version: 1.0.0, MIT.
- Applied requirements: proportion blockout before detail; realistic adult proportions; facial loops around eyes/mouth/jaw; shoulder/elbow/knee/hip deformation loops; recessed eye sockets and brow structure; separate clothing meshes; animation-ready topology; avoid poles at eye/mouth deformation corners.
- Related skills already vendored in this project include realistic-style, sculpting, retopology, UV workflow, materials, texture workflow, hair grooming, cloth simulation, rigging, animation, camera cinematography, lighting, rendering and QA. The project's existing MIT attribution is retained.

## Additional free production references reviewed
1. Blender Studio — Realistic Human Research: https://studio.blender.org/training/realistic-human-research/
   - Production-derived guidance on base meshes, sculpting, retopology, sculpt layers, facial shapes, wrinkle consistency, clothing and baking.
2. Blender Studio — Creating Facial Shapes: https://studio.blender.org/training/realistic-human-research/creating-facial-shapes/
   - Facial expressions require attention to skin sliding and volume changes; build primary shapes before fine wrinkle detail and use close-up reference.
3. Blender Studio — Generic Retopology: https://studio.blender.org/training/realistic-human-research/retopology/
   - Lock retopology before later production; use topology appropriate to deformation and bake detail into normal/height maps where suitable.
4. MPFB2 official documentation and scripting samples:
   - https://github.com/makehumancommunity/mpfb2
   - MPFB's documented API covers skin materials, fitted body-part assets, clothes, hair, rigging and character presets.
5. Official MakeHuman system asset pack:
   - https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html
   - Official index marks the system assets used here CC0; the 267 MB pack contains skin, eyes, eyebrows, eyelashes, hair, clothes and shoes. The workflow pins and uses only this pack. Third-party packs must be separately licence-reviewed.
6. MPFB FAQ: https://static.makehumancommunity.org/MPFB/FAQ/is_it_really_free/
   - Core graphical assets (including base mesh, targets and skins) are CC0; add-on code licence is distinct from asset licence.

## Executed Blender production
- Workflow: `Free Photoreal Human Blender Production`
- Run: `47516447744` — completed success.
- Official Blender 4.2.3 LTS on GitHub Actions; no BlenderCloud, paid API, subscription or generation credits.
- MPFB2 v2.0.18, pinned upstream commit `d9648f3257a0b9712281d466245f30d656250154`.
- Base mesh: 19,158 vertices / 18,486 polygons.
- Rigify control rig: 1,090 bones; 363 weighted vertex groups.
- Equipped CC0 assets: high-poly eyes, eyebrows, eyelashes, teeth, short hair, male casual suit, shoes.
- MPFB asset library scanned: 68 skins, 33 eyes, 60 eyebrows, 20 eyelashes, 30 teeth, 5 tongues, 51 hair assets, 132 clothing assets.
- Output: Cycles 1024x1536 PNG, saved .blend, JSON report, idle smoke action.
- Artifact: `zackdfilms-photoreal-human-v1`, run 47516447744, 14-day retention.
- The PNG was downloaded and visually inspected.

## Honest quality assessment / remaining work
This is a successful, dressed, textured, rigged human asset and a materially improved first-pass hero render. It is **not** yet final film-VFX photorealism. The face is still generic and needs sculpted facial planes, expression blendshapes, skin pore/roughness close-up review and skin-slide checks. Hair is the CC0 short-hair asset rather than a bespoke cinematic groom. Clothing is a fitted system asset; clipping and deformation need a pose sweep. The current idle is a technical QA action, not a polished performance.
Next stages: detailed facial sculpt and expression shapes; inspect and lock facial/shoulder/hip topology; pore/normal/roughness lookdev; custom hair groom; wardrobe seam and fabric refinement; pose/deformation sweep; front/side/three-quarter and face/hand close-up QA; turntable and final approval.
