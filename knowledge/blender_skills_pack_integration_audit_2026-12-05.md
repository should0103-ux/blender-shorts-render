# Blender Skills Pack — Zackdfilms Integration Audit

**Audit date:** 2026-12-05  
**Upstream:** https://github.com/arjun988/blender-skills  
**Reviewed upstream snapshot:** commit `904f095d8f36a6e72adaebb08d07f884a074743d`  
**Upstream version advertised in README:** 1.3.0  
**License advertised:** MIT  
**Status:** Skill-pack study and integration design saved; live Blender execution not yet verified.

## 1. What this repository actually provides

The upstream project advertises 94 specialist Blender skills and 175+ reference files. It is primarily a collection of agent instruction/knowledge files, orchestration guidance, reference checklists, and client configuration examples. It is **not itself a Blender runtime, renderer, asset library, or standalone MCP server**.

Its intended architecture is:

`agent with skill instructions → BlenderMCP addon/server → running Blender → scene operations and screenshots`

The documented client installation paths are for Cursor, Claude Code, Kiro, and Codex. Its README describes the BlenderMCP addon as the execution bridge. The skill text alone does not grant Blender access.

## 2. Most relevant skill routes for Zackdfilms

| Zackdfilms task | Upstream skill route | Intended contribution |
|---|---|---|
| Orchestrate a complete shot/asset | `blender-director` | Analyze brief, select disciplines, order work, create a production brief |
| Photorealistic props and environments | `realistic-style` + `prop-artist` / `environment-artist` | Real-world scale, reference-led forms, PBR, high/low-poly and scan cleanup |
| Characters and creatures | `character-artist` / `creature-artist` + `sculpting` + `retopology` | Proportions, facial/deformation topology, clothing and animation-ready meshes |
| Materials and micro-detail | `uv-workflow` + `materials` + `texture-workflow` + `lookdev` | UVs, PBR maps, normal/AO/roughness detail, surface response and look iteration |
| Character/prop movement | `rigging` + `animation` | Skeletons, constraints, deformation checks, blocking-to-polish, action/NLA organization |
| Camera language | `camera-cinematography` | Lens choice, framing, target tracking, motivated camera moves, focus and composition |
| Lighting and atmosphere | `lighting` + `rendering` + `compositing` | Motivated sources, HDRI, volumetrics, samples, denoising, passes and grade |
| Delivery quality | `qa-review` + `asset-optimization` | Screenshot-backed defect list, explicit pass/fail, budgets and validation |

For Zackdfilms' short-form narrative workflow, these routes must be selected per shot and asset rather than blindly activating all 94 skills on every scene.

## 3. Transferable lessons from the eight supplied reference videos

The existing eight-video audit remains the evidence source. The Blender skills should consume its structured shot/asset/motion findings, not replace them.

- **Motion:** separate camera/image-plane movement from subject motion; use blocking, clear pose changes, arcs, overlap and secondary motion. Do not turn optical-flow pixel displacement into unverified physical camera speed.
- **Timing:** derive animation beats from the approved shot plan and measured reference timing; retain editable keyframes and named actions so timing can be revised.
- **Camera:** establish framing and lens feel before micro-detail; validate start, middle and end frames of each move. Use motivated dolly/orbit/pan/tilt rather than generic movement.
- **Assets:** prioritize silhouette and primary forms, then secondary structure, then tertiary details. Use real-world scale references and reusable asset variants.
- **Photorealism:** use photographic references, measured scale, physically plausible PBR response, appropriate roughness/specular variation, high-to-low detail baking where justified, and lighting that reveals form. Texture detail cannot rescue incorrect geometry or camera framing.
- **Look development:** change one major variable per iteration (geometry, material, lighting, or camera), capture a comparison, record gaps, and stop at a defined QA threshold.
- **Rendering:** use fast preview settings for iteration and reserve production samples/resolution for approved shots. Validate color management, denoising, focus, motion blur and frame consistency.
- **Evidence discipline:** sampled frames, image-space flow, mixed audio measurements and inferred cut candidates remain proxies. Do not claim source camera transforms, rig curves, exact animation curves, isolated sound stems or calibrated lens data when those were not supplied.

## 4. Required Zackdfilms production route

For each approved shot:

1. Load the approved script, storyboard/shot plan, continuity constraints and selected reference-video evidence.
2. Run a director pass and create a structured asset/shot brief.
3. Establish real-world scale, camera framing, primary silhouette and blocking.
4. Build or source rights-cleared assets; retain provenance and non-destructive source copies.
5. Complete topology/UV/rigging only where the shot requires it.
6. Animate in passes: blocking → breakdown → spline/polish → secondary motion; validate loop/contacts and timing.
7. Apply materials/textures, lighting and look development.
8. Render low-cost previews, compare against reference and shot brief, then iterate from a written gap list.
9. Run screenshot-backed QA and technical checks before final render.
10. Preserve the .blend, linked assets, textures, animation data, render settings, preview/final frames and validation report.

Human approval remains required before production execution and publishing. Existing .blend files and renderer baselines must not be overwritten without approval.

## 5. Critical MCP compatibility finding

The upstream documentation expects capabilities such as `execute_blender_code` and `get_viewport_screenshot` (or equivalents) for its reference-analysis loop, scene audit, complex modifiers/UV work, render comparison and save/validation steps.

The previously inspected Zackdfilms Bldner connector exposed 18 named operations including scene/object inspection, object creation/modification, materials, lighting, camera, animation, preview/final rendering, viewport capture, export/save and job status. That inspected tool catalog did **not** expose an arbitrary Blender Python execution action, a general file/GLB import action, or a dedicated screenshot tool with the upstream name. Names and schemas must be re-inspected when the user reconnects the MCP.

Therefore:
- Do not assume upstream skill instructions are directly executable by the current Bldner connector.
- Build an explicit capability adapter mapping each skill action to the actual connected tool schema.
- For operations without a safe dedicated tool, record a blocked capability; do not silently pretend execution succeeded.
- A controlled Python execution/import bridge may be required for advanced Blender operations, but must be reviewed for permissions, file-path restrictions, backups, timeout handling and validation.
- Use the connector's actual viewport-capture operation if it can provide evidence; map it to the upstream screenshot role only after testing.
- Verify job completion by polling the real job-status operation and inspect resulting scene state/render artifacts.

## 6. Compatibility matrix to validate after MCP reconnect

| Capability | Upstream skill expectation | Current evidence | Required acceptance test |
|---|---|---|---|
| Scene inspection | Query scene/object state | Previously exposed | Read scene and object inventory without mutation |
| Object/mesh creation | Create and modify geometry | Previously exposed | Create a disposable test object, inspect dimensions/topology, then remove only that test object |
| Materials | PBR material creation/assignment | Previously exposed | Apply test material and inspect values/render |
| Camera | Lens/framing/movement | Previously exposed | Set camera and verify start/mid/end framing |
| Animation | Keyframes/actions/constraints | Previously exposed | Animate disposable object, inspect action/frame range and render preview |
| Lighting | Light/world configuration | Previously exposed | Set a test light and verify preview |
| Viewport evidence | Screenshot comparison | Viewport capture previously exposed | Capture image and compare to known scene state |
| Arbitrary bpy operations | `execute_blender_code` | Not exposed in inspected catalog | Mark blocked unless a safe, explicit execution tool is available |
| General asset import | GLB/FBX import | Not exposed in inspected catalog | Test supported import path and provenance |
| Render | Preview/final render | Previously exposed | Render a small disposable test scene; verify output file and job status |
| Save/export | Save project/export assets | Previously exposed | Save to a new test path; reopen/inspect; never overwrite baseline |

“Previously exposed” is a historical inventory, not a current live connection claim. Recheck the connector after setup.

## 7. Photorealism and animation readiness verdict

**Skill/knowledge coverage:** strong enough to plan a serious production workflow. The upstream pack covers modeling, materials, rigging, animation, camera, lighting, rendering and QA, and it provides useful reference-match iteration discipline.

**Actual Zackdfilms production capability:** not yet proven. A prompt pack cannot guarantee photorealism. Results depend on asset quality, geometry, textures, lighting, camera, renderer, available compute, actual tool capabilities and repeated visual QA.

**Required proof before claiming production-ready:**
- one representative hero prop/environment asset;
- one character/creature asset with a verified rig and a short approved motion test;
- one complete camera move with start/mid/end captures;
- one final-quality render and reference comparison;
- saved/reopened .blend and asset provenance;
- no silent failures in import, animation, render or export.

The eight reference videos should guide timing, shot grammar and asset detail, but new scenes must remain original rather than copying another creator's exact expressive work.

## 8. Immediate next actions

1. Keep Blender-dependent departments deferred until the user reconnects the intended Blender MCP.
2. On reconnect, inspect the live tool list and schemas; do not rely on this historical inventory.
3. Build and test the capability adapter against the compatibility matrix.
4. Add upstream skill knowledge selectively to the relevant Zackdfilms agent prompts and runtime routing.
5. Run disposable, reversible tests before using a production .blend.
6. Update Department 3, 3A, 4, 5, 6, 7 and 9 statuses only when their real validation gates pass.

## Source files reviewed

Upstream:
- `README.md`
- `SKILLS_GUIDE.md`
- `QUICKSTART.md`
- `docs/BLENDER_MCP_SETUP.md`
- `.claude/skills/blender-director/SKILL.md`
- `.claude/skills/realistic-style/SKILL.md`
- `.claude/skills/environment-artist/SKILL.md`
- `.claude/skills/character-artist/SKILL.md`
- `.claude/skills/prop-artist/SKILL.md`
- `.claude/skills/animation/SKILL.md`
- `.claude/skills/rigging/SKILL.md`
- `.claude/skills/camera-cinematography/SKILL.md`
- `.claude/skills/lighting/SKILL.md`
- `.claude/skills/materials/SKILL.md`
- `.claude/skills/texture-workflow/SKILL.md`
- `.claude/skills/lookdev/SKILL.md`
- `.claude/skills/rendering/SKILL.md`
- `.claude/skills/qa-review/SKILL.md`
- `.claude/skills/references/mcp-tools.md`
- `.claude/skills/references/mcp-integration.md`
- `.claude/skills/references/reference-image-match.md`
- `.claude/skills/references/visual-match-checklist.md`
