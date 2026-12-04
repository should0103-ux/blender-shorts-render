# Reference Video Frame Audit — Supermarket Clip 01

## Provenance and inspection boundary
- Source: recovered previously uploaded `video.mp4` from the Zackdfilms reference library.
- Duration: 32.298933 s
- Frame size: 480 × 854 (portrait 9:16)
- Frame rate: 30000/1001 = 29.97003 FPS
- Frames: 968 (frame indices 0–967)
- Every consecutive frame pair was processed with dense Farneback optical flow at 240 × 427 analysis resolution: 967 adjacent-frame motion fields.
- Visual timeline was reviewed at 0.5-second intervals (65 timestamped frames), with additional checks around the strongest detected visual changes.
- This is an all-frame computational motion pass plus a dense visual sample, not a claim that a human manually inspected all 968 images individually. Fine semantic events between sampled timestamps may need a second targeted pass.
- No physical camera speed in m/s, actor speed in m/s, or real-world scale can be inferred from this clip alone. Optical flow is in analysis-image pixels per frame and mixes camera, character, object, parallax, and cut effects.

## Whole-clip motion measurements
Dense optical flow was computed between all consecutive frames:
- Median per-pair flow magnitude across the clip: 0.952 analysis pixels/frame.
- 90th-percentile flow magnitude across the clip: 5.839 analysis pixels/frame.
- Mean per-pair median flow magnitude: 1.635 analysis pixels/frame.
- Mean per-pair 90th-percentile flow magnitude: 6.933 analysis pixels/frame.
- Highest per-pair median flow: 10.677 analysis pixels/frame.
- Highest per-pair 90th-percentile flow: 22.356 analysis pixels/frame.
- Strong histogram discontinuities cluster around 14.7 s, 22.1–22.6 s, and 25.6–25.9 s. Treat these as candidate edit/transition regions, not automatically as exact cut frames; the image changes may include rapid reframing, overlays, or motion.

These statistics describe image motion, not pure camera motion. A production agent must not convert them into a camera velocity without separating static-background motion from moving subjects and objects.

## Shot / action timeline from visual review
Timecodes are approximate, sampled at 0.5 s. Use native frame timestamps for final shot-boundary confirmation.

| Approx. time | Observed composition and action | Camera / motion reading | Planning lesson |
|---|---|---|---|
| 0.0–0.5 s | Medium view of a uniformed supermarket worker in the aisle. | Establishing character view; subject occupies left/central field. | Establish character, location and screen direction before the incident. |
| 0.5–2.0 s | Abrupt tighter, low-angle/close view of the worker as the narration introduces the emergency. | Fast scale/framing change; likely cut or rapid push-in. Confirm exact edit frame before recreating. | Change shot scale to increase urgency; do not fake a push if the source is a cut. |
| 2.0–4.5 s | Worker moves toward a person lying on the supermarket floor; low floor-level wide view reveals aisle depth and shelves. | Strong perspective and low camera height; character movement is more salient than measured global flow. | Keep floor plane, body placement and aisle axis readable. |
| 4.5–6.5 s | Blue-vested staff member shown in low-angle close framing, then leans/reaches toward the person. | Close reaction/action coverage; body motion has a clear reach/lean phase. | Break action into approach, reach, hold and reaction rather than one generic animation. |
| 6.5–8.0 s | Wider low view shows several staff around the person. | Wider spatial reveal; camera remains near floor level. | Preserve who is where and which side each character approaches from. |
| 8.0–9.5 s | Symmetrical long view down the supermarket aisle; staff small in the distance. | Strong centered vanishing point; comparatively calm composition. | Use a spatial reset / establishing view after close action. |
| 9.5–11.5 s | Cut to storefront/exterior-facing composition with two standing figures. | Clear change of scene axis and lighting/background. | Treat as a new setup; don't carry aisle perspective into the storefront shot. |
| 11.5–13.5 s | High overhead view of staff/person; boxes and large umbrellas become visible as props. | Top-down spatial explanation; prop layout is the visual subject. | Asset inventory must include prop states and ground-plane positions. |
| 13.5–15.5 s | Umbrellas and boxes dominate; tighter, darker/partly occluded view of the person beneath/near the props. | Framing narrows and becomes more obstructed. | Track umbrella open/closed state, orientation, overlap and character visibility continuously. |
| 15.5–17.5 s | Return to overhead/wide store layout; large clock graphic appears over the scene to indicate elapsed time. | Graphic/time-passage device layered over the scene; scene geography remains legible. | Separate diegetic props from editorial overlays; time jump must be represented in edit and sound as well as image. |
| 17.5–20.5 s | Store continues operating; shoppers/staff move around the prop arrangement. | Wider views and overhead/oblique views alternate; background extras create secondary motion. | Define background loop density and ensure extras do not steal focus. |
| 20.5–22.5 s | Overhead view; a bright red directional/measurement-like graphic appears near the floor, with people moving around the scene. | Graphic overlay adds explanatory emphasis; character positions shift around the central event. | Overlay must be tracked to the intended world/screen position and not drift across cuts. |
| 22.5–25.5 s | Close shots of customers and a phone; screen shows an upload/progress-style graphic. | Fast cut into insert/detail coverage; phone screen is a key narrative prop. | Create dedicated insert shot; phone orientation, hand grip and screen UI must match across frames. |
| 25.5–27.5 s | Close view of a young customer holding a phone; red line/graphic and additional people appear in the background. | Another sharp framing/scene change around 25.6 s; foreground phone/user dominates. | Preserve phone hand, eyeline, screen direction and graphic attachment point. |
| 27.5–30.5 s | Red-uniformed responders/staff move through the aisle with a wheeled stretcher/cart; several figures accompany them. | Group movement across a wide aisle; multiple moving subjects create layered motion. | Plan group blocking, wheel rotation, gait cycles, path clearance and background reactions separately. |
| 30.5–32.3 s | Brief upward/monitor view, then cut to a suited speaker in a darker storefront/interior setup. | Strong scene transition; final medium/full figure framing is comparatively stable. | End on a distinct resolution/setup shot; maintain screen direction and give the final speaker a settled pose. |

## Motion-analysis interpretation
### Camera vs subject
The current dense-flow pass is useful for identifying motion intensity and abrupt changes, but it is not a reliable camera tracker by itself. Moving people, moving props, parallax, motion blur, and cuts all affect the field. The next analysis pass should:
1. Detect candidate cuts first and never smooth motion across them.
2. Track features on static background regions (shelf edges, ceiling fixtures, floor seams, walls), excluding people, products, umbrellas, carts and overlays.
3. Fit a robust global affine/homography transform to background tracks; report translation, rotation, scale and residual error per frame.
4. Estimate subject/prop motion as residual optical flow after compensating for background/camera motion.
5. Track separate regions for head, torso, hands, feet, wheels and key props when visible.
6. Convert image displacement to normalized screen coordinates; only convert to world units if a known scene scale and camera calibration exist.

### Speed, acceleration and easing
For every tracked entity and camera:
- Store position per frame and compute velocity from consecutive positions.
- Compute acceleration from velocity differences; smooth only with a documented filter and retain raw values.
- Identify anticipation, acceleration, peak speed, deceleration, overshoot, follow-through and settle.
- Report duration in frames and seconds, plus normalized screen displacement.
- Classify motion as linear, ease-in, ease-out, ease-in-out, stepped/held, cyclic or impact-like only when the curve supports it.
- Distinguish animation cadence from source FPS. A 29.97 FPS export does not prove the animation was authored at 30 unique poses per second; inspect duplicate/near-duplicate frames and motion cadence.

### Animation detail checklist
For characters: root translation, body lean, head turn, gaze, shoulder/arm arcs, hand contact, foot plants, stride cadence, weight transfer, overlap and settle.
For props: pickup/contact/release frames, pivot axis, rotation, inertia, collision/occlusion, state changes and continuity.
For wheeled objects: path, wheel rotation, acceleration, stopping distance, caster swivel and contact with floor.
For environment: background extras, subtle lighting changes, screen graphics, reflections and shadow movement.
For each item, record evidence confidence and frame ranges. Do not invent unseen micro-motion.

## Agent training requirements
Visual Direction and Shot Planning must consume this audit as a structured reference, but only when a reference-analysis payload declares the matching clip ID. They must:
- Request/consume native FPS, dimensions, frame count, cut candidates, camera transform series, subject tracks, action phases and confidence labels.
- Separate camera motion from subject/prop motion.
- Specify camera move curves (start/end pose, duration, easing, hold, settle) instead of vague labels like "dynamic camera".
- Specify subject motion in phases with frame/time boundaries, path, speed profile, contact points and final pose.
- Include animation overlap, secondary motion and prop/environment continuity where visible.
- Add a verification note when exact tracking is unavailable; never fabricate numerical camera speeds or animation measurements.
- Use this clip to learn analysis methodology and transferable staging/editing lessons, not copy the scene sequence, characters, branded UI, exact shot design or distinctive expression.

## Reusable output schema for each analysed shot
```json
{
  "clip_id": "supermarket_reference_01",
  "shot_id": "S01",
  "start_frame": 0,
  "end_frame": 14,
  "start_seconds": 0.0,
  "end_seconds": 0.467,
  "fps": 29.97003,
  "framing": "medium",
  "camera": {
    "movement": "locked_or_unverified",
    "translation_px_per_frame": null,
    "rotation_deg_per_frame": null,
    "scale_change_per_frame": null,
    "easing": "unverified",
    "confidence": "visual_estimate"
  },
  "entities": [
    {
      "entity": "uniformed_worker",
      "screen_path": [],
      "motion_phases": [],
      "peak_speed_normalized_per_second": null,
      "contact_events": [],
      "final_state": "standing",
      "confidence": "visual_sample"
    }
  ],
  "continuity": {
    "screen_direction": "record_if_known",
    "prop_state": [],
    "lighting_state": "record_if_known"
  },
  "evidence": "frame_sample_plus_dense_flow",
  "unknowns": []
}
```

## Training boundary
This is a reference knowledge and evaluation asset. It does not fine-tune model weights. The orchestration runtime must inject the audit or derived tracking data into the relevant agents. A truly sub-frame semantic audit requires targeted frame crops/tracks and review of the relevant intervals; the current visual timeline is sampled every 0.5 seconds while dense flow covers every adjacent frame pair.

### Frame-to-frame cadence check
A second consecutive-frame comparison was run across all 967 adjacent pairs after resizing to 240×427 grayscale:
- Mean absolute pixel difference ranged from 1.327 to 53.565 intensity levels.
- No adjacent pair fell below the deliberately conservative near-identical threshold of 0.05 mean intensity levels.
- This suggests the export does not contain exact/near-exact repeated frames under this test. It does not establish the animation's authored pose rate or rule out held poses, because a static camera/background may still change through subtle noise, overlays or other layers. Per-entity cadence still requires subject-region tracking.

## Second-pass camera-compensated motion analysis

A reproducible OpenCV pipeline was added at `tools/analyze_reference_video.py`. It reads the source video, tracks image features with Lucas–Kanade optical flow, estimates a per-frame partial-affine transform with RANSAC, flags histogram discontinuities, and samples dense Farneback residual motion after subtracting the global transform.

Measured on this clip:
- 967 adjacent frame pairs received a sparse feature / affine estimate.
- 809 pairs passed the quality gate: at least 25 tracked features, at least 0.35 inlier ratio, histogram distance below 0.16 and median reprojection error below 2.5 analysis pixels.
- Median absolute estimated image translation on accepted pairs: 3.54 source px/frame horizontally and 4.09 source px/frame vertically; 90th percentiles 16.44 and 25.01 px/frame.
- Median absolute rotation estimate: 0.111 degrees/frame; 90th percentile 0.683 degrees/frame.
- Median absolute scale change: 0.77%/frame; 90th percentile 4.97%/frame.
- Residual dense flow was sampled every third frame (~10 Hz). Its median per-sample 90th percentile was 5.61 analysis px/frame; the 90th percentile of those p90 values was 20.62.

Important interpretation:
- These are image-space estimates, not world-space camera speeds. The global affine fit is a camera-motion proxy, not guaranteed camera ground truth: without a semantic static-background mask, foreground features can contaminate it.
- Residual flow combines people, props, parallax, occlusion, overlays and lighting changes. It is not a semantic person track or body-joint track.
- Candidate discontinuities are at frames 442 (14.748s), 666 (22.222s), 674 (22.489s), 677 (22.589s), 768 (25.626s) and 775 (25.859s). The clustered candidates around 22–23s and 25.6–25.9s should be treated as transition/reframing regions and confirmed visually.
- No verified person/pose model or weights are bundled. Exact per-character identity, wrist/ankle trajectories and body-part speeds remain unmeasured. The agents must keep those values null unless a verified detector/tracker adapter supplies person masks, IDs and keypoints.

Structured measurements are stored in `knowledge/reference_video_motion_analysis_supermarket_01.json` and injected into the selected agent payload alongside this audit. Re-run the analyzer with:
```bash
python tools/analyze_reference_video.py input.mp4 output.json --clip-id supermarket_reference_01
```
