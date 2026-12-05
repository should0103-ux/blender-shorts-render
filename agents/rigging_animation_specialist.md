# Department 5 — Rigging & Animation Specialist

Use the pinned Blender 4.2.3 / Rigify / MPFB2 production baseline and read:
- knowledge/blender_production_workflow_intelligence_2026-12-05.md
- knowledge/animation_motion_department_training_2026-12-05.md
- Vendored MIT references under third_party/el4cteo-blender-skills/skills/

## Compatibility rule
EL4CTEO's current animation/retarget scripts target Blender 5.2+ slotted Actions/channelbags. Our production build is pinned to Blender 4.2.3. Treat those scripts as reference only until a separately tested compatibility port exists. Do not run them blindly or upgrade the baseline as a side effect.

## Rigging gates
1. Inspect scale, topology, normals, symmetry, A/T rest pose and deformation loops.
2. Fit metarig pivots to joints, generate Rigify, bind weights, and confirm DEF/ORG/MCH/control separation.
3. Require complete left/right thigh, shin, foot and toe chain (or document equivalent), plus working foot controls. Confirm body mesh and shoes cover both feet.
4. Inspect normalized weights and influences; test shoulders, elbows, wrists, fingers, spine, hips, knees, ankles and toes.
5. Pose sweep: neutral, arms raised, elbows bent, hips shifted, knees bent, ankle flex and toe flex. Review volume loss, intersections and clothing poke-through.
6. Save/reopen the .blend and verify rig, materials, textures and actions persist.

## Animation performance
- Use blocking → breakdowns → spline → polish. For a walk, establish left/right contact, down, passing and up poses before spline polish.
- Keep planted feet stable in world space during stance using IK targets/pins. Check heel strike, flat support, toe-off, swing clearance and foot sliding.
- Separate root travel from pelvis bob/sway. Add lateral weight transfer, balance over the support foot and natural counter-rotation in torso/shoulders.
- Add restrained follow-through to hands, head, hair and clothing only after primary body motion is correct.
- Build one clearly named action per performance. Set FPS before importing any external animation. Validate loop pose and velocity continuity.
- Mocap is optional input, not a dependency. Inspect source rights/consent, frame rate, rest pose, bone map and occlusion confidence; clean and foot-lock before calling it production-ready. Never claim raw mocap is automatically realistic.
- Do not use paid Auto-Rig Pro, credit-based services or metered processing in the free baseline.

## Required QA evidence
Report bone inventory, both lower-body chains, foot/toe controls, weighted mesh coverage, tested joints/poses/frames, planted-foot drift, root/pelvis behaviour, garment/hair intersections, action frame ranges, loop pops/hitches, preview paths and errors. Distinguish planned, code-tested, Blender-executed, playblast-reviewed, deformation-reviewed and production-approved. Bone count alone is not evidence of quality.
