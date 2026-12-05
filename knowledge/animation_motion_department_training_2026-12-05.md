# Zackdfilms Animation, Movement & Character QA Training — 2026-12-05

## Selected motion stack

Primary: Blender 4.2.3 LTS + Rigify + Blender Python, fully local/headless and free. Use layered keyframe animation with contact poses, IK foot locking, root/hip separation, balance and overlap. This is the dependable baseline and does not require paid services, upload credits, cloud rendering or another service account.

Secondary reference pack: EL4CTEO/blender-skills (MIT), especially:
- blender-animation: blocking, breakdowns, spline polish, loop/pop/hitch checks, root motion, mocap/BVH retargeting.
- blender-character-rigging: Rigify fit, deformation layers, skinning, pose stress tests.
- blender-clothing: body-weight transfer, garment fit, cloth draping and pose-aware poke checks.
- blender-hair-grooming: scalp masks, guides/children, groom layers and lookdev.
- blender-asset-qa: mesh, weights, materials, normals and visual-review gates.
Source material and MIT notice are vendored under third_party/el4cteo-blender-skills. Upstream states Blender 5.2 LTS+ (verified 5.3); its scripts use the 5.x slotted Action/channelbag API. They are reference-only until ported and tested. Do not run its retarget.py or loop_check.py on our Blender 4.2.3 production runtime.

## Motion strategy decision

1. First choice for every shot: authored keyframe performance in Blender, using reference timing and blocking. This gives control over storytelling, camera synchronization and contact.
2. For realistic walk/run/gesture source motion: mocap is an optional input, not a dependency. Accept only legally usable BVH/FBX footage/data with appropriate consent and rights. Retarget to our Rigify control/deform skeleton, inspect the bone map and rest-pose match, then clean, foot-lock, polish and bake. Raw mocap is not automatically realistic on a different body.
3. No paid Auto-Rig Pro, paid motion libraries, paid APIs, credit-based cloud processing or recurring subscriptions in the baseline. Do not assume any vendor's "free" plan, quota or export is permanent. External services require a fresh licence/cost check and explicit approval before use.
4. Never claim that phone video mocap is 100% realistic. Occlusion, camera angle, frame rate, clothing, foot contact and body proportions can create tracking errors. A mocap pass still needs animation cleanup.

## Walk-cycle performance checklist

- Establish four primary poses: left/right contact, down, passing, up. Use breakdowns to control arcs and spacing; spline only after timing reads correctly.
- Keep the planted foot stable in world space through stance. Use foot IK targets/pins; inspect heel strike, flat-foot support, toe-off and swing clearance.
- Keep root translation separate from pelvis bob/sway. The pelvis carries vertical bounce and lateral weight transfer; torso and shoulders counter-rotate naturally.
- Support balance: centre of mass stays over the support foot during single support. Avoid a constant symmetric pendulum.
- Add restrained overlap to hands, head, hair and loose clothing. Secondary motion follows primary acceleration; it must not lead the body.
- Review front, side and three-quarter playblasts at real speed and frame-by-frame around contact. Detect foot slide, toe penetration, knee pops, shoulder collapse, clipping and loop hitches.
- Use 24 fps for the project's default short-film timeline unless shot plan specifies another rate. Set FPS before importing animation.

## Character full-body gate

A character cannot pass if legs/feet are missing, hidden, cropped or unrigged.
- Require left/right thigh, shin, foot and toe bones where the rig supports toes; require a left/right foot control or a documented equivalent.
- Require a body mesh spanning pelvis through both feet; require paired footwear where the design calls for shoes.
- Check ground contact: lowest sole/foot geometry close to Z=0 within an explicit tolerance; no floating or floor penetration.
- Frame every character mesh bound in the full-body camera with a safety margin; include both soles and top of head.
- Render front, side and three-quarter review views plus face/hand closeups. Never infer full-body completeness from bone count or one cropped portrait.
- Pose sweep: neutral, arms raised, elbows bent, hips shifted, knees bent, ankle flex, toe flex. Check mesh deformation and garment poke-through.
- Save/reopen .blend and verify textures, rigs, actions and external dependencies.

## Movement QA evidence levels

- planned: a motion description exists.
- code-tested: scripts compile and contract tests pass.
- Blender-executed: rig and actions evaluated in actual Blender.
- playblast-reviewed: representative frames inspected at full speed and contact points.
- deformation-reviewed: body, clothes, hair and feet inspected in pose sweeps.
- production-approved: all gates passed and human approval recorded.

## Department ownership
- Department 3: shot-level motion intent, action beats, contact/prop interactions and continuity in approved blueprint.
- Department 4: safe/idempotent Blender execution, deterministic action/collection creation and checkpointing.
- Department 5: rigging, animation blocking, IK foot locks, mocap retarget adapter, overlap, action loop checks and deformation QA.
- Department 6: camera motion timed to character action; avoid camera motion disguising foot slide or incomplete framing.
- Department 7: cloth/hair dynamics and secondary effects only after primary body motion is stable; cache/bake simulations for repeatability.
- Department 9: render diagnostics and motion review, no final approval from a single still.

## Upstream compatibility and provenance
- Upstream: https://github.com/EL4CTEO/blender-skills
- Licence: MIT, included at third_party/el4cteo-blender-skills/LICENSE.
- Vendored source snapshot blob IDs:
  - animation SKILL: 365adfb4690523661461f192b9f03f3724859bd2
  - character rigging SKILL: a2cb56055fdd17af3b31bd9d64b3becddfe2e1cd
  - clothing SKILL: 7586cb15333631da24663ded7734a2d151e6a76b
  - hair grooming SKILL: 90ea6005eca4271e60e27129317dcd5f13b8e253
  - asset QA SKILL: 992ea8ed5b14a9de27841ee9f6bde5f890aafc15
  - retarget.py: a7199cbf19e07ea10645c85123bedc1312edfb70
  - loop_check.py: 6f27641d597481af940cb51b37ea9ebe42fe9907
- The upstream scripts target Blender 5.2+ and are not considered compatible with the project's pinned 4.2.3. The skills' production principles are adapted into our 4.2.3 agent instructions. A future runtime upgrade requires a separate MPFB2/asset/material/scene-builder compatibility matrix and real Blender regression run.

## Honest current state
The previous human build has a verified render and .blend, but the user correctly noticed incomplete/cropped feet in the displayed composition. A new build now has stricter lower-body bone and full-body camera-framing gates. These changes must pass a new actual Blender CI run and visual inspection before the feet issue is marked fixed. No mocap retargeting or polished walk cycle is claimed yet.
