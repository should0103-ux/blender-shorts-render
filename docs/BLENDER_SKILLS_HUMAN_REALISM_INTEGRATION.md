# Blender Skills Pack Integration — Zackdfilms Human Realism

## Source and provenance
- Upstream: https://github.com/arjun988/blender-skills
- Upstream snapshot audited: `904f095d8f36a6e72adaebb08d07f884a074743d` (2026-12-05 audit snapshot)
- Upstream declares MIT; its LICENSE is retained at `third_party/blender-skills/LICENSE`.
- 16 relevant specialist skill files are vendored under `.claude/skills/`.
- This is a curated integration for human character production, not a claim that the complete 94-skill upstream repository has been copied or that the pack is installed inside Blender itself.

## Installed skill routes
1. `blender-director` — plan and route the production.
2. `realistic-style` — real-world scale, physically plausible materials, high/low-poly strategy.
3. `character-artist` — anatomy-aware body, face, clothing and animation-ready character structure.
4. `sculpting` — primary and secondary forms, controlled surface detail.
5. `retopology` — deformation-friendly topology and edge loops.
6. `uv-workflow` — seams, UV layout and texel density.
7. `materials` — physically based surface response.
8. `texture-workflow` — texture baking and channel discipline.
9. `hair-groom` — scalp coverage and strand flow.
10. `cloth-sim` — garment fit and simulation workflow.
11. `rigging` — skeleton, IK/FK, constraints and deformation checks.
12. `animation` — readable motion, cycles, graph editor and NLA.
13. `camera-cinematography` — lens, framing and camera movement.
14. `lighting` — key/fill/rim, HDRI and exposure.
15. `rendering` — Cycles/Eevee, sampling, denoising and color management.
16. `qa-review` — screenshot-backed ship/no-ship review.

## Required human-character route
`blender-director → realistic-style → character-artist → sculpting → retopology → uv-workflow → materials → texture-workflow → hair-groom + cloth-sim → rigging → animation → camera-cinematography → lighting → rendering → qa-review`

## Execution contract
- Read the installed skill before its stage. Skills are instructions, not executable Blender code.
- Use the live Blender MCP tool schemas; never assume a skill's example tool names exist in the connected MCP.
- Keep Blender operations in the Blender runtime. GitHub stores scripts, configs, prompts, tests and evidence.
- Never claim a human model, rig, animation or render exists until the relevant task completed and the output was inspected.
- Human proportions, clothing, skin and facial features are handled neutrally and non-sexually. Use a generic adult character unless a safe, specific brief is approved.
- The generated asset must have provenance, licence/terms evidence, SHA256, scale and import validation before production use.
- Visual QA requires rendered turnarounds and close-ups; static CI is not visual QA.

## Current blockers
- The GitHub integration can store and statically test Blender Python, but the connected Blender MCP must be available for import, scene inspection, render and screenshot QA.
- Historical MCP inventory did not expose arbitrary Python execution or general asset import. Reinspect current schemas at reconnect; use the verified local Blender CLI route if available.
- Meshy balance was checked: 100 credits. A generic adult character pipeline using reference image + smart-topology model + texture + rig check + rig + one animation is estimated at 33 credits. No credits have been spent. Obtain explicit approval for the 33-credit run before generation.


## Live connected Blender runtime diagnostic (2026-12-05)
The connected MCP diagnostic was queried after integration and returned:
- MCP endpoint healthy; 30 tools registered; one persistent OAuth connection.
- Blender executable unavailable; `blenderAvailable=false`; no Blender version reported.
- Xvfb unavailable and no active virtual display.
- Headless render probe unavailable because Blender executable is missing.
- Workspace storage: approximately 3 GiB free; CPU-only runtime.
- Blender Skills service reports 94 skills and 175 references verified against the 30-tool MCP registry.

**Result:** the skills are installed and recognized by the service, but the Blender runtime is not ready to execute a character build. Do not create a production project, submit a final render, or claim a photorealistic human asset until the Blender binary and render probe are healthy. The current service guidance points to its root Dockerfile installing Blender 4.2.3 LTS, Xvfb and Mesa libraries; deployment access is not exposed through the current MCP tool catalog, so this code session cannot patch/redeploy the running service.
