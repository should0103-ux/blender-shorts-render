# Multi-video Production Intelligence Pack — 2026-12-04

## Evidence boundary and method
Analysed all eight user-supplied MP4s using FFprobe/FFmpeg/OpenCV. Checked duration, resolution, frame rate and audio stream; sampled visual frames every 2.5 seconds; estimated image motion at about 10 Hz using sparse optical flow and partial-affine fitting on frames reduced to one-third size; measured mono audio RMS, spectral centroid and zero-crossing rate after decoding/resampling.

Important limitations:
- Optical-flow/affine values are image-motion proxies contaminated by subject animation, prop motion, parallax, occlusion, cuts and reframing. They are not calibrated camera velocity, lens movement or world-space speed.
- Histogram changes are cut candidates only; movement and lighting can create false positives.
- Audio statistics cannot identify music, BPM, key, instruments, exact SFX, voice identity or stems. No reliable ASR or source separation was available in this pass. Embedded captions are visual evidence only.
- Source 3D scenes, rig topology, animation curves, camera transforms, focal lengths and DAW stems are not recoverable from compressed MP4s.
- Observations below are from sampled frames and measurable file metadata; interpretations are labelled as production recommendations, not facts about the original creator's workflow.

## Shared production grammar

### Story and editing
1. Open on a legible premise, unusual subject or action; the first visual should communicate the situation quickly.
2. Tie each visual to the current narration clause: demonstrate, explain, contrast, establish scale, or show consequence.
3. Use proof inserts: mechanisms, object details, readable screens/signs, reaction faces, scale graphics and environmental evidence.
4. Alternate wide context, medium action, close detail and reaction/payoff. Avoid a flat slideshow of unrelated images.
5. Build causal progression: setup → complication → evidence/mechanism → escalation → consequence → emotional or explanatory payoff.
6. Use cutaways to compress time or explain invisible processes, then return to the main subject.
7. End on a clear reveal, consequence or question rather than an arbitrary final frame.

### Camera and motion
- Every camera move needs a reason: follow an action, reveal evidence, establish geography, or emphasize consequence.
- Alternate stable readable coverage with short energetic moves. A camera should not compete with the action it explains.
- Use macro/close inserts for mechanisms and evidence; low subject-height views for animals/characters; overhead views for spatial relationships.
- Push-ins, pans, tracking, orbit fragments and reframing are shot-specific tools, not constant wobble.
- Define start framing, end framing, screen-space subject position, acceleration, settle and intended cut point.
- Maintain screen direction, eyelines, prop state, character orientation and environment geography across cuts.

### Animation and performance
- Stage anticipation, main action, follow-through and settle.
- Validate contact: feet on ground, hands on props, wheels on surfaces, weight shifts and collision.
- Secondary motion (fur, clothing, ears, loose props, dust, sparks) supports primary motion and follows timing/physics.
- Emotional beats need distinct poses and holds; do not animate every frame at equal intensity.
- For a transformation, show baseline, intermediate adaptation and final readable state; prove the movement in a full-body shot.
- Use close-ups for critical interaction and wide shots to prove it works in context.

### Assets and environments
- Prioritize silhouette, story function and camera-distance readability over polygon count.
- Keep a coherent style family per sequence: proportions, roughness, texture density, palette and lighting response.
- Build reusable hero characters, supporting cast, vehicles, hero props, modular rooms/streets and set dressing.
- Establish place with a few strong anchors: layout, signage, palette, key props and lighting direction.
- Hero props must read at phone size and in close-up; track scale, pivots, UVs, textures, dependencies and contact points.
- Keep background contrast/detail below the hero subject.
- References teach broad production principles, not permission to copy distinctive characters, branded designs, exact shots or protected artwork.

### Lighting and VFX
- Use lighting as story information: bright clean daylight for demonstrations; cool blue/green for institutional mystery; warm practical pools for intimate scenes; stronger contrast for revelation/action.
- Effects should have a visible source, direction, duration, interaction and decay: sparks, electrical glow, dust, smoke, energy or atmosphere.
- Avoid generic full-frame overlays. Preserve silhouettes, visual hierarchy and caption readability.
- Use motion blur only when it supports fast movement.

### Sound workflow
- Treat voiceover as the narrative spine; land cuts on meaningful words/clauses when practical.
- Separate narration, music, ambience, action SFX and transition accents into independent stems.
- Duck music under narration; restore it in pauses or visual-only beats.
- Use motivated accents for contact, reveals, movement and transitions; do not hit every cut with a loud effect.
- Build a cue sheet against the approved shot timeline; record music/SFX rights and source metadata.
- Measure integrated loudness and true peak on actual exports. The RMS values in this report are not mastering targets.
- Exact soundtrack identity, BPM, key, instruments and stems for these uploads remain unknown pending a listening-based audio pass.

## Individual video analyses

### A. How-A-Cats-SnapYT.App.mp4
30.293 s; 360×640; 29.970 fps; AAC stereo 48 kHz.
- Visual progression: macro cat/fur/tongue detail → tiny curved spine and loose-fur explanation → hook-like surface close-up → human demonstrator and tool → result close-up.
- Assets/animation: stylized cat anatomy, layered fur, tongue surface, small hook/spine geometry, human demonstrator and grooming tool. Contact between tongue/fur and tool/hand is the key interaction.
- Environment/look: saturated cyan/blue clean background, simplified green ground, bright soft light and strong subject separation.
- Camera: extreme macro framing; reframe between microscopic detail and human-scale demonstration. Keep camera restrained while inspecting tiny geometry, then use a more decisive reframe for the demonstrator.
- VFX: no dominant spectacle effect visible in sampled frames; the micro-detail is the spectacle.
- Audio metrics: median RMS 0.172; p90 0.246; median spectral centroid 2.77 kHz. These do not identify music or SFX.
- Transfer: use macro inserts to make invisible mechanisms understandable; keep the background quiet.

### B. Inside An Armored Executive Car
43.710 s; 480×854; 29.970 fps; AAC stereo 44.1 kHz.
- Progression: occupants inside vehicle → interior control insert → exterior action → door/lock details → sparks/impacts → reinforced-window demonstration → street escape and visibility gag.
- Assets: occupants, vehicle interior/exterior, controls, door/window mechanisms, pursuer, supporting vehicles and urban street.
- Environment/look: bright stylized urban street, blue sky, clean facades and saturated vehicle colors; strong vehicle silhouette.
- Camera: interior mediums, close control/lock inserts, exterior wides, low vehicle angles and pursuit coverage. Match action between a control insert and its visible consequence.
- VFX: electrical glow/arcs, sparks, impact accents and smoke-like environmental effects. Tie each effect to a visible cause and decay.
- Audio metrics: median RMS 0.197; p90 0.300; median centroid 2.35 kHz. Loudest one-second windows near 19–20 s; this does not prove which sound occurs.
- Transfer: explain a complex object one feature at a time, then demonstrate its consequence in a wider shot.

### C. Why You Might Sympathize With Thanos
60.467 s; 720×1280; 30 fps; AAC stereo 44.1 kHz.
- Progression: dramatic character/action opener → population-scale graphic → character close-ups → industrial/urban context → historical/social inserts → domestic TV/reaction scenes → direct viewer question.
- Assets: fictional armored antagonist, crowds, globe/population graphic, industrial site, bank/street, domestic room, television and phone. Treat these as categories; do not recreate protected character likenesses or branded designs.
- Environment/look: switches between battle spectacle, explanatory graphics, institutional/urban spaces and blue-toned domestic interior. The change of visual register widens the argument.
- Camera/edit: alternate close character coverage with wide scale-establishing images, text/graphic inserts and domestic reactions. Use spectacle-to-everyday contrast as an attention reset.
- VFX: atmospheric battle imagery, fire/smoke-like cues and graphic overlays; keep explanatory graphics clean.
- Audio metrics: median RMS 0.171; p90 0.252; median centroid 2.42 kHz. Loudest sampled second at 36 s; soundtrack cue remains unknown.
- Transfer: alternate individual, population, institution and household scales to make abstract arguments concrete.

### D. The Dog That Learned To Walk Upright
32.099 s; 480×854; 29.970 fps; AAC stereo 44.1 kHz.
- Progression: dog in street → recovery/care and mobility aid → assisted movement → upright posture → full-body upright walking in multiple contexts.
- Assets: consistent dog character/markings, vehicle, recovery props, mobility aid, suburban pavement/yard and human companion.
- Environment/look: bright suburban exterior, paving, house frontage and greenery; simple daylight backgrounds keep the dog readable.
- Camera: low dog-height tracking, medium/full-body gait views and close inserts that explain the change.
- Animation: gait is the hero. Show a stable baseline, gradual adaptation, then validate balance, foot contacts, hip/shoulder shifts and tail/ear secondary motion. Avoid a pose-only jump.
- VFX: no dominant spectacle VFX; daylight and readable performance carry the sequence.
- Audio metrics: median RMS 0.216; p90 0.323; median centroid 2.48 kHz. Loudest seconds near 2, 8 and 4 s; no source labels inferred.
- Transfer: prove a physical change with repeated full-body movement shots and consistent character design.

### E. Why This Morgue Left The Light On
33.166 s; 480×854; 29.970 fps; AAC stereo 44.1 kHz.
- Progression: morgue worker/cold room → coworker at wall switch → night exterior → cold-room beds → emotional close-ups → empty institutional spaces → return to switch/door action.
- Assets: staff, covered beds/gurneys, cold-room shelving, wall switch, exterior building, doors and corridors.
- Environment/look: cool blue palette, tiled surfaces, dark night exterior and practical overhead lighting; repeated room geometry builds unease.
- Camera: switch/hand insert, wide exterior establishing, room geography, reaction close-ups. Hold selected shots longer than action-led clips.
- VFX: lighting state is the key effect; any flicker/change should be motivated and controlled. Subtle atmosphere must not obscure subjects.
- Audio metrics: median RMS 0.109; p90 0.172; median centroid 1.75 kHz, lowest median level/centroid in this set. This suggests a quieter file-level profile, not a verified horror score.
- Transfer: build suspense through spatial repetition, negative space, a small action insert and deliberate lighting state.

### F. He Inherited A Possible Picasso
34.568 s; 480×854; 29.970 fps; AAC stereo 44.1 kHz.
- Progression: family/sickroom → newspaper discovery → artwork close-up → historical street context → character recognition → studio/testing → artwork/signature inserts → valuation reveal.
- Assets: family/patient characters, newspaper, paintings, inspection props, studio table, calendar and historical street figures. The artwork is the evidence prop and must stay consistent.
- Environment/look: blue clinical/family interior, brown studio work surface and historical street; palette shifts distinguish present discovery from context.
- Camera: inserts on newspaper, artwork, signature and testing details alternate with reaction and establishing shots. Use controlled push-ins to guide attention to evidence.
- VFX: no dominant spectacle effect; prop continuity, lighting and framing carry the reveal.
- Audio metrics: median RMS 0.174; p90 0.279; median centroid 2.31 kHz. Stronger one-second windows around 3, 17 and 22 s; cue identity unknown.
- Transfer: object mysteries need ordered evidence—discovery, inspection, verification, consequence—plus reactions that explain why each detail matters.

### G. Supermarket reference (video.mp4)
32.299 s; 480×854; 29.970 fps; AAC stereo 44.1 kHz.
- Progression: supermarket aisle/characters → staff/customer interaction → overhead spatial view → boxes/umbrellas as props → workers/customers react and move through the aisle.
- Assets: grocery shelves/product rows, staff, customers, boxes, umbrellas, carts and aisle architecture. Repeated shelf layout preserves geography.
- Environment/look: saturated blue walls/ceiling, bright overhead strips, orderly shelves, polished floor and strong aisle perspective.
- Camera: character-level mediums, low/close action angles, overhead geography and wide aisle-axis views. Overhead coverage clarifies prop/body placement.
- VFX: no major VFX signature; clarity and prop choreography dominate.
- Audio metrics: median RMS 0.131; p90 0.210; median centroid 2.34 kHz. No sound source inferred.
- Transfer: create a reusable modular environment; use overhead and aisle-axis shots to orient viewers before close action.

### H. How-Gamers-Ruined-SnapYT.App.mp4
37.163 s; 360×640; 29.970 fps; AAC stereo 48 kHz.
- Progression: snowy game-world action → multiple player avatars → group memorial/tribute → player interaction → emotional close-up → sudden fantasy-action interruption.
- Assets: varied player avatars, snowy terrain, trees, campfire, memorial/photo props, fantasy characters and energy effects. Keep a clear hero player and readable group blocking.
- Environment/look: dark snowy outdoor map, cool blue ambient light and warm campfire/memorial practical light.
- Camera: wide group shots establish multiplayer geography; memorial/photo inserts give emotional context; return to group coverage before a sharp late action beat.
- VFX: warm firelight, glow/energy burst and snowy-night atmosphere; effect interrupts a calmer rhythm.
- Audio metrics: median RMS 0.160; p90 0.246; median centroid 1.86 kHz. Loudest seconds cluster around 27 and 30–34 s; cannot assign them to specific SFX.
- Transfer: establish a quiet communal moment, use a close detail to communicate meaning, then introduce a controlled interruption.

## Quantitative summary
All files are vertical 9:16-ish MP4s at approximately 29.97/30 fps. Durations range from 30.29 to 60.47 seconds. Seven are 360×640 or 480×854; one is 720×1280.
- Motion proxy was computed at ~10 Hz on one-third-size frames. Median absolute horizontal translation ranged about 17.8–43.8 analysis px/s; vertical 17.9–49.3; median absolute rotation 1.17–8.09 deg/s. These are not physical camera speeds.
- All files contain AAC stereo audio; six are 44.1 kHz and two 48 kHz.
- Median RMS ranges about 0.109–0.216; median spectral centroid about 1.75–2.77 kHz. Not LUFS, true peak, BPM, stem balance or sound-class labels.

## Department training directives

### Department 1 — Topic + Script
Create a beat sheet with one visual proof idea per narration clause. Tag hook, premise, evidence, mechanism, complication, escalation, consequence, emotional pivot, payoff and question/CTA. Prefer visualizable nouns/verbs; abstract claims need a graphic, prop, character action, scale comparison or evidence insert. Keep scripts original; references are structural/production evidence, not text to closely paraphrase. Include breath/pause/emphasis notes without claiming exact reference music timing.

### Department 2 — Pre-production, Planning & Direction
Every shot record must include shot scale, subject, action, environment, camera intent, motion profile, duration, transition, caption-safe area, audio cue intent and continuity notes. Each move needs motivation and start/end framing. Add visual escalation and shot-scale alternation. Include VO/music/ambience/SFX cue columns; unknowns stay unknown. Attach reference IDs and distinguish observation from inference.

### Department 3 — Blender Asset & Scene Production
Specify reusable hero characters, supporting cast, hero props, modular environments, signage/UI and set dressing. Record scale, silhouette, material response, texture density, rig/motion needs, pivots/contact points and camera-distance readability. Require anticipation/action/follow-through/settle, contact validation, secondary-motion limits, narrative lighting and causal VFX. Preserve character proportions, prop state, screen direction and geography.

### Department 3A — Asset Sourcing & Intake
Find style-compatible assets, not merely popular/free ones. Score visual match, shot utility, technical readiness and rights confidence separately. Require preview evidence at intended camera distance. Do not call low-poly blockout assets cinematic final assets. Verify exact item licence, attribution, third-party likeness/trademark/art rights and provenance. Record hash, dimensions, polycount, rig/clips, texture dependencies and Blender import result before marking ingested.

### Department 4 — Camera / Animation / Scene Execution (future gate)
Translate shot intent into explicit camera paths and action curves. Use screen-space composition targets and measured frame-to-frame displacement; never copy noisy optical-flow values as physical camera velocity. Validate foot/prop contact, collision, follow-through, blur and cut continuity. Render blocking previews before final lookdev. Write new versioned scene files; do not overwrite existing .blend files.

### Department 5 — Lighting / VFX / Compositing
Match contrast and color temperature to story function. Effects require source, direction, duration and decay; preserve silhouettes and caption legibility. Use atmosphere for depth, not as a blanket filter. Maintain hierarchy: hero subject > evidence prop > environment detail.

### Department 6 — Sound Design / Mix
Keep VO/music/ambience/SFX as separate stems. Create cue sheets against shot timing. Duck music under narration; reserve transients for meaningful action/reveals. Measure integrated loudness and true peak on exports. Verify music/SFX rights and preserve creator/source metadata. Never infer a reference soundtrack from RMS/centroid alone.

### Department 7 — QA / Continuity / Evaluation
Evaluate story-to-visual alignment, phone-size readability, continuity, asset consistency, motion quality, lighting hierarchy, caption safe zones, audio intelligibility, mix balance and rights provenance. Evaluate broad production quality, not pixel-copy similarity. Record failed shots and revise only affected shots.

## Mandatory evidence contract
Every agent must label: **Observed** (directly visible/measured), **Inferred** (plausible interpretation), **Unknown** (not recoverable) and **Recommendation** (original Zackdfilms production rule). Never turn inference into fact. Never claim model-weight training, soundtrack identification, Blender import or exact camera speed without a corresponding test.
