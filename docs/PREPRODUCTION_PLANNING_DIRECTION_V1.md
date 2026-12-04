# Pre-production, Planning & Direction Department v1

## Purpose
The second Zackdfilms department converts an approved script into a production blueprint before 3D modeling, animation, rendering or editing.

## Specialist sequence
1. Script Breakdown — maps every approved beat into timed scenes without rewriting narration.
2. Visual Direction — defines the original visual bible: art direction, palette, materials, lighting, environments, camera and continuity rules.
3. Asset Breakdown — inventories reusable Blender assets, dependencies, complexity, priority and licensing checks.
4. Shot Planning — creates a timed shot list with framing, lens, camera movement, action, asset references and accuracy labels.
5. Continuity Review — checks coverage, timing, asset references, continuity, feasibility and creates an ordered production handoff.

## Reference-video training
The department now includes `knowledge/reference_video_visual_grammar.md`, based on visual observations recorded from reference videos previously supplied in the Zackdfilms project:
- Misty countryside with a stone staircase, railway tracks and a distant mountain monument.
- Storm field with storm clouds, wind-blown debris, bending trees and a path leading toward a tree.
- Stylized 3D supermarket sequence, previously analysed at approximately 32.3 seconds, 968 frames, 29.97 FPS and 480×854, with characters, props, camera work, lighting, reflections and editing.

The knowledge pack turns these observations into transferable principles for scene composition, atmosphere, environmental animation, camera intent, character/prop continuity, lighting and sound planning. The visual-direction and shot-planning agents are instructed to consult it. The goal is original Zackdfilms production, not shot-for-shot imitation.

Important: the pack records earlier analysis; it is not a claim that all original video files were reopened and re-audited in this implementation session. For a future clip-specific run, pass actual video-derived annotations. Inspect at native FPS; claim frame-by-frame review only when every frame was actually inspected. Mark uncertain details as inferred or unknown.

## Runtime contract
Entry point: creator_studio.preproduction.run_preproduction_department(approved_script, agent_call, production_constraints=...). The injected callable accepts agent name, instruction text and payload, and returns strict JSON text. No model provider or credentials are embedded.

The script must include approval_status="approved", narration and target_duration_seconds. The beat_map should contain beat_id entries with start/end times. Blender and vertical-video constraints can be supplied in production_constraints.

## Quality gates
- Every approved beat maps to at least one scene.
- Scene and shot durations each sum exactly to the approved runtime.
- Every scene is covered by at least one shot.
- Every shot asset reference exists in the asset inventory.
- Continuity review confirms all four coverage checks.
- Blockers stop readiness; incomplete review requires revision.
- Human approval is mandatory before 3D asset creation and animation.

## Deliverables
Timed scene breakdown; visual direction bible; asset inventory and reuse plan; camera-ready shot list; continuity report; ordered production handoff.

## Boundaries
This is a testable orchestration and validation layer, not an autonomous Blender renderer. It does not create meshes, rig characters, animate scenes, render frames or publish videos. A live run needs an injected model adapter. A result marked ready_for_human_approval still requires a human decision.


## Frame-aware reference-video audit — Supermarket Clip 01

The recovered `video.mp4` reference has now received an all-frame computational motion pass and a timestamped visual review:
- 32.298933 seconds, 480×854 portrait, 30000/1001 FPS, 968 frames.
- Dense optical flow computed for all 967 consecutive frame pairs at reduced analysis resolution.
- Visual review sampled every 0.5 seconds (65 timestamps), with extra attention to the strongest discontinuity regions.
- Candidate transition regions were detected around 14.7s, 22.1–22.6s and 25.6–25.9s.
- The audit records the shot/action progression, camera-vs-subject motion limitations, animation phase checklist, prop continuity and frame-aware analysis schema in `knowledge/reference_video_frame_audit_supermarket_01.md`.

Visual Direction and Shot Planning agents now have explicit instructions to separate camera movement from character/prop movement, avoid interpreting global optical flow as camera velocity, define easing and action phases, and preserve confidence/unknown labels. Their outputs now request actionable camera curves and frame-based animation timing.

The analysis does not claim calibrated world-space speed or manual semantic inspection of every frame. Optical flow covers every adjacent pair; semantic visual review is sampled at 0.5-second intervals. Exact camera speed, subject speed and sub-frame micro-actions require background segmentation/tracking, subject masks, and camera calibration where available. The new evaluation suite `evals/reference_video_motion_cases.json` checks these boundaries and agent behaviors.

This is agent knowledge, instructions and evaluation training, not model-weight fine-tuning. The runtime still needs to inject the relevant reference audit/tracking payload into each agent call.

### Runtime reference injection

Reference audits are opt-in and selected by stable clip ID. For the recovered supermarket clip, call:

```python
run_preproduction_department(
    approved_script,
    agent_call,
    production_constraints={"target_fps": 29.97, "frame_size": [480, 854]},
    reference_video_ids=["supermarket_reference_01"],
)
```

The runtime loads the general visual grammar plus the selected frame audit and includes them in the agent payload. This keeps unrelated projects from being silently biased by a reference clip. Unknown clip IDs are surfaced in `unavailable_reference_video_ids`; agents must not invent missing audit data.

### Second-pass motion analysis and remaining boundaries

The supermarket clip now has camera-compensated image-motion estimates stored in `knowledge/reference_video_motion_analysis_supermarket_01.json`. The reproducible analyzer is `tools/analyze_reference_video.py`. It uses tracked image features and RANSAC affine fitting for every adjacent frame pair, then estimates residual dense flow at approximately 10 Hz. The runtime injects both the frame audit and structured motion metrics into the selected agents.

The affine transform is a camera-motion proxy, not guaranteed ground truth; no semantic static-background mask is bundled. Residual flow is not an individual character/limb track. A verified person detector/segmentation/pose model and weights are not yet part of this repository, so exact body-part speeds remain explicitly unmeasured. Do not fabricate those values. A future tracker adapter must provide persistent person IDs, masks/bounding boxes, keypoints, confidence and frame timestamps; the agent prompts already accept that evidence and otherwise require nulls/qualitative phases.

The latest automated tests cover structured reference-motion injection. This is the strongest reproducible image-motion analysis available with the current OpenCV-only dependencies; it does not claim physically calibrated camera speed or full semantic mocap.
