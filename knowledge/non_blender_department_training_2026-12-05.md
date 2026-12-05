# Non-Blender Department Training Pack — 2026-12-05

## Scope
This pack extends the eight-video reference analysis to departments that can be specified and validated without a live Blender connection:
- Department 8: Audio & Sound Design
- Department 10: Editing & Final Assembly (editorial plan/timeline only)
- Department 11: Post-production Quality Assurance
- Department 12: Publishing & Distribution (metadata/packaging drafts only)
- Department 13: Performance Analytics (only with real platform metrics)

Deliberately deferred until Blender MCP is operational and the Department 3A gate is passed: 3A final import validation, Department 4 scene execution, Department 5 rigging/animation, Department 6 camera execution, Department 7 lighting/VFX implementation, and Department 9 rendering/compositing. Their existing reference lessons remain knowledge-only.

## Evidence discipline
The eight supplied files are compressed final videos, not editable source projects. Available evidence includes file metadata, sampled visual progression/contact sheets, approximate 10 Hz image-motion proxies, cut candidates, and mixed-track RMS/spectral measurements. These do not reveal source stems, exact music, BPM, instruments, sound effects, camera transforms, animation curves, or source editing timelines. Do not convert proxies into ground truth. Every agent distinguishes observed, inferred, unknown, and recommended.

## Shared lessons transferred downstream
- Cat macro explainer: close details can explain invisible mechanisms; keep audio detail sparse enough not to compete with narration.
- Armored-car explainer: explain one feature at a time, then show its wider consequence; cue mechanism, contact, and consequence distinctly.
- Scale/argument explainer: move between individual, population, institutional, and household contexts; audio perspective should change intentionally with visual scale.
- Upright-walking dog story: repeated full-body proof and gradual progression matter; do not invent exact reference beats from mixed audio.
- Morgue-light mystery: repeated institutional spaces, negative space, and deliberate holds; preserve quiet and room tone instead of filling every pause.
- Possible-artwork inheritance: ordered evidence inserts and reactions; use restrained accents for discovery, inspection, verification, and reveal.
- Supermarket sequence: spatial orientation and prop choreography; preserve ambience and contact cues that clarify action.
- Gaming memorial sequence: contrast group context, intimate detail, and a late interruption; use a restrained bed, meaningful space, and a motivated transition.

## Department 8 — Audio & Sound Design
Build a cue sheet from approved narration and shot timings. Keep VO, music, ambience, action SFX, transitions, and room tone separable. Mark cue in/out, purpose, priority, ducking, fade, sync anchor, source and licence. Narration intelligibility outranks music density. Reserve transient accents for meaningful contact, mechanism, reveal, or transition; do not accent every cut. Use reduced density for suspense and emotional holds. Do not identify exact music/SFX or BPM from aggregate measurements. On actual exports, check integrated loudness, true peak, clipping, phase/mono compatibility, dialogue intelligibility, and platform playback. Set targets from the delivery spec, not reference RMS.

## Department 10 — Editing & Final Assembly
Create an editorial timeline plan with shot IDs, exact durations, VO phrase anchors, transition type, caption-safe region, sound cue IDs, and continuity checks. Build causal progression: premise → evidence/mechanism → complication → consequence/payoff. Alternate wide orientation, medium action, close evidence, and reaction when each changes what the viewer understands. Use macro inserts for mechanisms, wide proof for full-body movement, overhead/axis views for geography, and ordered evidence inserts for mysteries. Maintain screen direction, eyelines, prop state, character orientation, and geography. Cut candidates are review hints, never automatic cut truth. Actual render/assembly integration is deferred.

## Department 11 — Quality Assurance
Evaluate story-to-visual alignment, first-second premise clarity, phone-size readability, shot coverage, causal continuity, prop/character consistency, caption safe zones, transition integrity, audio intelligibility, mix headroom, rights/provenance, export dimensions/FPS, and media integrity. Every finding includes severity, timestamp/shot ID, observed evidence, expected behavior, reproducible check, and recommended correction. Separate objective failures from subjective polish. Score communication and quality, not pixel-copy similarity. Never pass a render merely because an upstream job says success; inspect output artifacts.

## Department 12 — Publishing & Distribution
Prepare platform-specific metadata and export requirements from a human-approved final master. Generate title/description/tag/thumbnail brief variants without deceptive claims, unsupported facts, or copied branded artwork. Validate aspect ratio, resolution, frame rate, codec/container, audio, captions, safe zones, rights and attribution. Publishing is disabled by default; explicit human approval is required for account, schedule, caption, and publish action. This department drafts and validates packaging; it does not post.

## Department 13 — Performance Analytics
Analyze only real platform analytics supplied by the user or a connected platform: impressions, views, viewed-vs-swiped, retention, average view duration, completion, rewatch, engagement, traffic source, and publish cohort/time window. Separate measured results from hypotheses. Map retention events to story/shot only when timestamps align. Propose one-variable follow-up tests. Do not claim causation from correlation, compare incomparable cohorts, or fabricate missing metrics. If no data is supplied, return awaiting_metrics.

## Handoffs
- Audio receives approved script, shot IDs, durations, and emotional intent; returns cue sheet and mix checklist.
- Editing receives approved shot plan, cue sheet, captions, and continuity invariants; returns edit decision list and timeline validation.
- QA receives rendered master, script/shot plan, captions, cue sheet, rights ledger, and export spec; returns pass/revision/block.
- Publishing receives only a QA-passed master and approved factual claims/branding; returns a metadata/export package with publish_authorized=false.
- Analytics receives real metrics and exact published-video ID/time window; returns evidence-backed diagnosis and test proposals.

## Definition of done
Prompt/knowledge/evaluation coverage is not production deployment. Operational status requires provider adapter, representative end-to-end inputs, artifact inspection, and approval-control tests. No model-weight fine-tuning is claimed.