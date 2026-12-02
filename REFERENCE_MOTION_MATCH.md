# Reference motion-match specification

Goal: reproduce the supplied reference clips' motion language for the user's own 3D short. Preserve the approved story and shot order; do not substitute a static slideshow or simple object sliding. This is a target specification, not a claim that the current render already matches.

## Source references inspected

- `1000031730.mp4` (~37.1 s): third-person/gameplay-style story. Character movement in a shared environment, group gathering, prop/action close-ups, memorial reveal, reaction and a fast final transition.
- `1000031731.mp4` (~74.1 s): first-person driving. Continuous two-hand steering, wheel rotations, hand repositioning, road motion/parallax, dashboard inserts, sudden vehicle loss-of-control and exterior crash shots.
- `1000031732.mp4` (~60.4 s): first-person indoor story. Camera/head bob, hand-held snack/phone, dog entering and moving toward camera, dog bark/jaw/head action, phone raise/tap/message beats, then a human walk-in reveal.

These clips demonstrate three distinct motion systems. The production must choose the system that belongs to each shot; don't force a third-person walk cycle into first-person POV shots.

## Non-negotiable animation checks

1. Character movement is skeletal: hips, knees, ankles/feet, shoulders, elbows, wrists, neck/head. Root translation alone does not count as a walk.
2. Feet contact the ground and transfer weight; no foot skating. Use planted-foot intervals and root displacement matched to stride.
3. Hand actions have contact: reach -> grasp/contact -> lift/transport -> use (stir/tap/eat) -> release/return. The prop must follow the hand during contact.
4. Eating requires hand/food-to-mouth path, head/jaw motion, chew beats, then hand return; do not merely move the character or food object.
5. Animals require body gait plus independent head, tail and jaw/bark motion where the action calls for it.
6. First-person shots need animated forearms/hands and camera body motion. Driving requires both hands to follow the steering wheel as it rotates.
7. Camera motion is motivated by action: tracking, push-in, macro scale jump, POV sway, reaction cut, overhead reveal. Don't use random camera drift.
8. Each action is reviewed at contact poses and transition frames, not just at the start/end.

## Researcher + ants + yogurt short: action continuity

Keep the 33.1-second reference story structure and visual order:

- 0–1 s: extreme ant/jar-mouth macro hook.
- 1–4 s: ants around milk; hand places cloth over jar.
- 4–7 s: person carries/places the covered jar into an ant nest; camera follows downward.
- 7–11 s: macro transition to microscopic bacteria/green particles spreading.
- 11–18 s: floating milk/fat/protein-like blobs and molecular motion; several scale/angle inserts.
- 18–23 s: return to ants and jar; show interaction from close and overhead angles.
- 23–28 s: person retrieves jar, opens it, reveals yogurt-like result; hands and jar occupy frame.
- 28–31 s: tasting close-up followed by contamination/parasite visual twist.
- 31–33.1 s: reaction and final warning gag.

Use the same story beats and action order; improve the animation fidelity, not the story. The current script draft that uses a bowl and simply places an ant near milk is not a faithful blocking match and must be revised to the jar/cloth/nest sequence above.

## Implementation notes

`scripts/character_motion.py` provides reusable root path, humanoid walk, eat, insect gait, prop path and head reaction helpers. It requires a per-asset bone-name/local-axis map. Before final rendering, import each chosen GLB, inspect its actual armature, map the bones, render a short motion test, and correct axes/contacts. The helper library is not yet a completed or validated scene render.

## QA gate

For each shot, make a contact sheet at:
- action start,
- first contact,
- maximum action pose,
- release/return,
- cut/transition frame.

Reject and revise if hands miss the prop, feet slide, jaw/hand timing is absent, camera obscures the action, or the character's scale/pose differs materially from the intended reference frame. Repeat preview -> compare -> fix until the visible mismatch list is empty or the asset/rig imposes a documented limit.
