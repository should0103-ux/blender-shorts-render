# Eight-video Deep Audit Addendum — 2026-12-04

This addendum extends the first-pass knowledge pack with a second visual review of representative frames, higher-density motion sampling, shot-change candidates, and additional mixed-audio measurements.

## Method and confidence

- All eight uploaded MP4s were re-opened from the current conversation's mounted files.
- FFprobe confirmed duration, dimensions, nominal frame rate, video and audio streams.
- OpenCV sampled motion at approximately 10 Hz (one measurement per three frames at ~29.97 fps), using sparse Lucas–Kanade tracks and partial-affine RANSAC on reduced frames. This is a **screen-space motion proxy**, not camera telemetry.
- Candidate cuts were detected from colour-histogram change at ~2 Hz. A candidate can be caused by a cut, fast motion, lighting change or large occlusion; it is not a definitive edit decision.
- FFmpeg decoded mono audio at 8 kHz for 250 ms RMS windows. A separate 22.05 kHz pass measured spectral centroid, rolloff, zero-crossing rate, onset strength and rough frequency-band energy shares.
- Visual contact sheets were made from evenly spaced representative frames. This is a stronger audit than a title/metadata-only review, but it is **not a literal inspection of every frame**.
- Audio is still a mixed master. Spectral tempo estimates are not confirmed music BPM; they can be driven by narration, effects or edits. No stem separation, speech transcript, exact soundtrack identification or instrument/SFX attribution is claimed.

## Cross-video production principles now added to department guidance

1. **Narration-to-image contract:** each shot must perform a clear job for the current spoken clause: establish, demonstrate, prove, compare, escalate, or resolve.
2. **Evidence ladder:** move from a readable wide/context shot to a medium action, then a close proof/detail insert, then a reaction or consequence.
3. **Scale changes are deliberate:** macro biological detail, human-scale demonstrations, vehicle-scale props and large game-world vistas each need different camera distance and motion restraint.
4. **Animation readability:** prioritize silhouette, contact points, weight transfer, anticipation, follow-through and a clean held pose. Do not add secondary motion that obscures the narrated mechanism.
5. **Environment continuity:** maintain screen direction, prop placement, lighting direction, time-of-day palette and spatial landmarks across cuts. Re-establish geography after an insert or major location change.
6. **Camera hierarchy:** lock the frame for inspection; use a motivated push/pan/orbit/follow only when it reveals information or tracks the subject. Fast reframing belongs on transitions or high-energy beats, not every shot.
7. **VFX hierarchy:** use effects to clarify cause or consequence and preserve a readable subject silhouette. Match light, shadow, reflections, motion blur and contact to the scene.
8. **Sound cue hierarchy:** narration remains intelligible; music provides emotional bed; transient SFX mark visible contacts/reveals; ambience anchors the location. Duck competing layers around important words.
9. **Edit rhythm:** cut on information changes, meaningful movement, reveal, or sound cue—not on a fixed timer. Use short proof inserts within longer emotional/context beats.
10. **QA:** evaluate both individual shots and transitions. A technically attractive shot still fails if geography, character identity, prop state, narration timing or sound continuity breaks.

## Video-by-video visual audit

### 1. How-A-Cats-SnapYT.App.mp4
- **File:** 30.23 s, 360×640, 29.97 fps, 906 frames, AAC stereo 48 kHz.
- **Observed visual progression:** cat face/grooming context → extreme close-ups of tongue surface and fur contact → macro explanation of the small hook-like geometry → human demonstrator → close demonstration/result.
- **Animation/asset lessons:** the hero asset is the cat head/tongue/fur system; close detail must remain stable under macro framing. Fur direction and contact deformation are more important than broad body motion in the explanatory inserts. The human demonstrator provides a scale reset after abstract macro imagery.
- **Environment/look:** simplified cyan/blue explanatory background and clean close-up staging keep the small mechanism legible; use restrained background detail and controlled depth of field.
- **Camera/edit:** frequent scale changes between face, macro surface and demonstrator. Macro shots should be stable enough to inspect; transitions can carry the energy. Histogram cut candidates (seconds): 0.93, 1.87, 7.47, 8.41, 8.88, 9.34, 14.48, 14.95, 17.75, 22.42, 25.69, 27.09, 27.56, 28.03, 28.96.
- **VFX:** no dominant spectacle effect observed; the explanatory geometry/detail itself is the visual hook.
- **Audio evidence:** mixed-audio RMS median 0.224 (8 kHz windows); spectral centroid median ~2769 Hz; rough tempo estimator ~108 BPM (unconfirmed). The sound layers cannot be reliably assigned to voice/music/SFX from spectral data alone.
- **Department actions:** Character/rigging agent: close-up facial/tongue/fur deformation checklist. Asset agent: macro-ready high-detail geometry and texture requirements. Camera agent: macro scale and stable inspection framing. Sound agent: subtle contact accents under clear narration, pending listening verification.

### 2. Inside An Armored Executive Car
- **File:** 43.71 s, 480×854, 29.97 fps, 1,310 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** passenger/interior context → close explanatory inserts of interior controls and vehicle features → exterior vehicle coverage → stylized action/reaction and consequence imagery → return to vehicle/interior and road context.
- **Animation/asset lessons:** the car is a hero prop requiring consistent exterior/interior identity, repeatable door/window states, clean reflective surfaces and readable close-up components. Keep character blocking and vehicle geometry consistent across interior/exterior cuts.
- **Environment/look:** bright urban street and industrial/modern building context, contrasted with a cool-toned cabin. Establish the street once, then use inserts without losing vehicle orientation.
- **Camera/edit:** alternates cabin close-ups, exterior medium/wide views and detail inserts. Camera changes should clarify which side/interior zone is being shown. Candidate histogram changes: 6.07, 10.74, 11.68, 12.15, 14.01, 17.28, 19.15, 19.62, 21.02, 22.42, 22.89, 32.23, 32.70, 38.30, 40.17, 42.04 s.
- **VFX:** stylized electrical/impact and smoke/fire-like spectacle elements are visible in the sampled frames. For our pipeline, treat these as non-operational cinematic effects: prioritize light interaction, silhouette readability, compositing continuity and safe fictional presentation; do not reproduce real-world attack methods or procedural details.
- **Audio evidence:** RMS median 0.258; centroid median ~2357 Hz; rough tempo estimate ~123 BPM (unconfirmed). No claim about exact engine, impact or music stems.
- **Department actions:** Asset agent: one canonical vehicle asset with interior/exterior variants. Scene agent: continuity map for vehicle orientation and cabin geography. VFX agent: effect integration checklist only. Sound agent: separate narration, low-frequency bed, transient accents and exterior ambience during later listening pass.

### 3. Why You Might Sympathize With Thanos
- **File:** 60.47 s, 720×1280, 30 fps, 1,814 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** dramatic character/world opening → wide game-world/civilization scale → hero-character close-up → ruined/aftermath environments → intimate human reaction scenes → explanatory screen/news insert → final personal-choice/question beat.
- **Animation/asset lessons:** combine a recognizable hero character, crowds/background populations, architecture, destruction-state environments and domestic-scale characters. The strongest contrast is between huge world-scale imagery and quiet human-scale reaction.
- **Environment/look:** shifts between outdoor urban/game landscapes, damaged environments, indoor domestic rooms and screen inserts. Use palette and lighting to signal each context while maintaining a coherent visual narrative.
- **Camera/edit:** character close-ups punctuate wider world-building shots; environmental scale shots need readable silhouettes and clear foreground/midground/background layers. Candidate changes: 1.5, 2.0, 3.5, 4.5, 6.5, 10.5, 11.0, 13.0, 15.0, 25.5, 36.5, 37.0, 53.5, 56.0, 59.0 s.
- **VFX:** large-scale environmental atmosphere and stylized energy/action imagery appear. Reusable lesson: compositing, atmospheric depth and light direction must agree with the environment; avoid spectacle that hides the story subject.
- **Audio evidence:** RMS median 0.233; centroid median ~2423 Hz; rough tempo estimate ~117 BPM (unconfirmed).
- **Department actions:** Script agent: alternate macro consequence with individual human perspective. Environment agent: build reusable outdoor, damaged and domestic sets. Camera agent: establish scale before close-up. Sound agent: contrast broad low-energy ambience with more focused emotional passages; exact score remains unknown.

### 4. The Dog That Learned To Walk Upright
- **File:** 32.10 s, 480×854, 29.97 fps, 962 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** dog in street context → veterinary/clinical scene → support-device and limb-detail inserts → dog gradually shown upright/balancing → human/dog emotional payoff and street return.
- **Animation/asset lessons:** the dog character needs a consistent recognizable coat pattern and proportions across shots. The upright movement reads through silhouette, center-of-mass shift, balance correction, foot placement and restrained follow-through. Close inserts explain the support concept; wider shots prove the overall movement.
- **Environment/look:** clinical cool-toned interior contrasts with brighter outdoor residential street. The transition between these spaces should preserve the character's scale and visual identity.
- **Camera/edit:** close details are intercut with medium/wide movement coverage. Use a stable side or three-quarter view when evaluating gait; use reaction framing for emotional payoff. Candidate changes: 2.34, 2.80, 3.74, 6.07, 11.21, 15.42, 25.69, 26.16, 28.03 s.
- **VFX:** no major spectacle VFX observed; animation and staging carry the story.
- **Audio evidence:** RMS median 0.296; centroid median ~2489 Hz; rough tempo estimate ~112 BPM (unconfirmed).
- **Department actions:** Character animation: gait, balance and contact-point QA. Asset team: consistent dog model/coat materials plus clean support props. Camera team: show full-body movement before detail. Continuity: track which support state is active in each shot.

### 5. Why This Morgue Left The Light On
- **File:** 33.17 s, 480×854, 29.97 fps, 994 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** cool clinical room and staff activity → switch/hand close-up → character reaction → exterior night hospital establishing shot → return to interior corridors/room and child-focused emotional images → final switch/room detail.
- **Animation/asset lessons:** restrained character acting and hand interaction are central. Small gestures and held reactions carry more weight than large body movement. Props (beds, covers, switches, doors, signage) need consistent placement.
- **Environment/look:** strong cool blue/cyan clinical palette, hard clean practical lights, dark exterior night and selective warm skin/subject accents. The light/dark contrast is the central visual motif.
- **Camera/edit:** use controlled close-ups for switch/hand/reaction details and wide exterior shots to re-establish location. Avoid excessive handheld movement; suspense benefits from measured holds. Candidate changes: 3.27, 7.47, 8.88, 13.08, 15.42, 20.55, 21.02, 23.36, 25.23, 28.03, 28.50, 29.43, 32.70 s.
- **VFX:** atmosphere comes primarily from lighting, exposure contrast and location design; no dominant particle effect observed.
- **Audio evidence:** RMS median 0.150 (lowest median among these clips); centroid median ~1755 Hz; rough tempo estimate ~108 BPM (unconfirmed). This quieter/less bright mix is a measurable contrast, not proof of a particular soundtrack.
- **Department actions:** Lighting agent: motivated practical sources and blue night exterior continuity. Camera agent: deliberate holds and motivated close-ups. Sound agent: reserve dynamic space for narration and emotional pauses; exact music/SFX must be listened to.

### 6. He Inherited A Possible Picasso
- **File:** 34.57 s, 480×854, 29.97 fps, 1,036 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** intimate family/bedside scene → sewing-machine and family-object inserts → discovery of a painting/newspaper → street-vendor/uncle memory beat → painting inspection and authenticity uncertainty → final value/reveal framing.
- **Animation/asset lessons:** the painting is the central evidence prop and must remain visually consistent across close-ups, hand-held views and tabletop shots. Character eyelines and hand-to-object contact should direct attention to the evidence. Secondary props (sewing machine, newspaper, calendar, table) anchor the history.
- **Environment/look:** blue interior rooms, a simple street scene and tabletop inspection area. Each location should have a small set of distinctive continuity anchors.
- **Camera/edit:** use insert shots to reveal the painting's details, then reaction shots to show changing understanding. Hold the key evidence long enough to read before moving to the next beat. Candidate changes: 3.27, 3.74, 6.54, 10.74, 11.21, 11.68, 17.28, 17.75, 18.22, 22.42, 22.89, 23.36, 23.82, 24.76, 25.23, 27.09, 28.96, 33.17 s.
- **VFX:** no dominant spectacle effect; reveal is carried by prop detail, framing and character reaction.
- **Audio evidence:** RMS median 0.242; centroid median ~2312 Hz; rough tempo estimate ~112 BPM (unconfirmed).
- **Department actions:** Asset sourcing: inspect texture/resolution and rights for hero evidence props. Art direction: create readable, consistent artwork prop without copying protected artwork unnecessarily. Camera: evidence close-up then reaction. Script: preserve uncertainty rather than prematurely asserting authenticity.

### 7. video.mp4 (supermarket reference)
- **File:** 32.30 s, 480×854, 29.97 fps, 968 frames, AAC stereo 44.1 kHz.
- **Observed visual progression:** supermarket interior and shopper/employee context → product/shelf and aisle details → register/checkout and store circulation → exterior/vehicle/road context and return shots.
- **Animation/asset lessons:** modular shelves, products, checkout fixtures, baskets/carts, signs and character actions must share scale and contact logic. Repeated shelf assets need controlled variation to avoid obvious duplication.
- **Environment/look:** dense retail set with strong aisle perspective, practical overhead lighting, product colour variation and visible circulation paths. Keep signage and shelf labels legible only when they carry story information.
- **Camera/edit:** alternate overview shots that explain aisle geography with close prop/action inserts. Re-establish aisle direction after close-ups. Previously measured motion proxies on this clip are separately preserved in the reference-video audit; do not conflate those older estimates with camera ground truth.
- **VFX:** no major spectacle effect observed; the scene relies on environment density, prop animation and clean continuity.
- **Audio evidence:** RMS median 0.183; centroid median ~2350 Hz; rough tempo estimate ~123 BPM (unconfirmed).
- **Department actions:** Environment agent: modular retail kit and aisle layout rules. Asset agent: shelf/product variations and licence/scale checks. Continuity: product placement and character path tracking. Camera: wide-to-detail coverage.

### 8. How-Gamers-Ruined-SnapYT.App.mp4
- **File:** 37.10 s, 360×640, 29.97 fps, 1,112 frames, AAC stereo 48 kHz.
- **Observed visual progression:** game-character cold open → gamer/monitor context → expanded group activity in snowy game environment → personal memorial image/real-world grief insert → in-game memorial gathering → return to gamer/character and broader group consequence.
- **Animation/asset lessons:** intercut real-world gamer context with in-game characters and crowd staging. Crowd scale is communicated through repeated silhouettes and depth layers; hero characters need clear posing and focal separation.
- **Environment/look:** snowy outdoor game map, dark indoor gaming room, screen UI/news-style insert and memorial staging. Distinct palettes and screen framing make the reality/game transition understandable.
- **Camera/edit:** group wides establish scale, close character/reaction shots restore emotional focus, screen inserts provide context. Candidate changes: 2.80, 6.54, 11.68, 15.42, 21.49, 26.63, 27.09, 28.50, 29.90, 34.10, 35.50 s.
- **VFX:** motion blur/transition emphasis and atmospheric snowy environment are visible. Preserve readability of the main subject during fast group changes.
- **Audio evidence:** RMS median 0.216; centroid median ~1855 Hz; rough tempo estimate ~144 BPM (unconfirmed). This is a mixed-track periodicity estimate, not verified soundtrack tempo.
- **Department actions:** Scene agent: gamer-room/game-world cross-cut continuity. Crowd agent: staged density with hero silhouette. Camera: group wide to individual reaction. Sound: distinguish room tone, game ambience, narration and emotional music in a later source-separated/listening pass.

## Quantitative camera-motion proxy summary

Motion was estimated on frames reduced to 180×320 (or equivalent landscape size), at ~10 Hz. The p90 values below describe the 90th percentile of **absolute image-plane affine translation per sample interval**, in analysis pixels, not pixels/second and not physical camera speed.

| Video | Samples | p90 |dx| px/sample | p90 |dy| px/sample | p90 abs rotation °/sample | p90 abs scale change %/sample | median residual p90 px |
|---|---:|---:|---:|---:|---:|---:|
| Cats Snap | 297 | 40.09 | 42.96 | 5.58 | 21.24 | 24.88 |
| Armored Car | 434 | 28.38 | 33.78 | 3.60 | 16.10 | 17.29 |
| Thanos | 600 | 18.50 | 25.47 | 1.63 | 11.71 | 6.73 |
| Dog Upright | 320 | 18.72 | 31.72 | 2.54 | 13.30 | 9.67 |
| Morgue | 327 | 12.29 | 16.41 | 2.25 | 8.87 | 7.11 |
| Picasso | 344 | 31.57 | 23.74 | 5.56 | 13.49 | 12.19 |
| Supermarket | 319 | 27.47 | 30.86 | 3.62 | 18.24 | 12.43 |
| Gamers Ruined | 367 | 18.99 | 24.32 | 2.25 | 14.65 | 7.83 |

High residual motion means the single affine transform does not explain all image motion; it can reflect character/prop movement, parallax, occlusion, deformation, or cuts. Do not label the highest values as camera speed.

## Mixed-audio spectral summary

All values are measurements of the combined audio track. The rough tempo estimator is explicitly unverified and should never be used as a DAW tempo without listening/beat-grid validation.

| Video | RMS median (0.25s windows) | Spectral centroid median Hz | Spectral rolloff 85% median Hz | Rough tempo estimate BPM (unconfirmed) |
|---|---:|---:|---:|---:|
| Cats Snap | 0.224 | 2769 | 6880 | 108 |
| Armored Car | 0.258 | 2357 | 5922 | 123 |
| Thanos | 0.233 | 2423 | 5846 | 117 |
| Dog Upright | 0.296 | 2489 | 6374 | 112 |
| Morgue | 0.150 | 1755 | 3822 | 108 |
| Picasso | 0.242 | 2312 | 5792 | 112 |
| Supermarket | 0.183 | 2350 | 6158 | 123 |
| Gamers Ruined | 0.216 | 1855 | 3994 | 144 |

## Remaining gates before the next department

- **Soundtrack listening pass remains open:** need human/listenable review or reliable source-separated speech/music/SFX analysis before claiming exact cue maps, instruments, soundtrack BPM or sound identity.
- **Camera truth remains open:** actual camera transforms/lens/FOV require source scene files or calibrated reconstruction; current numbers are image-motion proxies only.
- **Animation truth remains open:** no rig/curve recovery from MP4 alone; actual pose/trajectory validation requires a suitable inference model and real run.
- **Asset Sourcing & Intake v1 remains a project gate:** its PR #6 still needs latest-head CI confirmation, actual rights-cleared asset binaries, hashes/provenance, representative Blender imports and a smoke render. Do not start Blender Execution & Automation until that gate passes.
- No model-weight fine-tuning, original source-project reconstruction, or production render is claimed.
