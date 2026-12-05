# Zackdfilms production resume runbook

This is the single resume point for future video sessions. Do not repeat the full department setup when its pinned inputs and verified outputs are unchanged.

## Current verified checkpoint (2026-12-05)

- Active working branch: `feature/blender-human-realism-v1`.
- Latest verified PR head at this checkpoint: `2558e5336b9d686c6a46d74dfec77ae7eb53584`.
- PR #11 is open and reported mergeable; it is not merged into the complete project stack.
- The latest PR-head CI set contained 12 workflows and all 12 completed successfully: pre-production, MPFB2 runtime, incremental production manifest, topic/script, Blender toolkit static validation, topic/script tests, FFmpeg assembly runtime, photoreal human production, free human runtime, Blender department contracts, Blender 4.2.3 headless smoke, and human static validation.
- The FFmpeg workflow validates assembly/audio/QA with synthetic test media. It is not evidence that a finished episode has been rendered.
- The photoreal human workflow validates a generated hero character. It is not a completed set of episode shots or a polished walk/action performance.

## Resume rules

1. Start by fetching the current PR head and its workflow runs. Never assume this checkpoint is still current.
2. Reuse the pinned Blender 4.2.3 and MPFB2/CC0 cache. The Blender runtime workflows now install and invoke Blender from the same cache directory.
3. Use `creator_studio.production_manifest` to hash inputs and shot signatures. Reuse an output only when its input signature matches and its file SHA-256 still matches. Re-render only changed, missing, or corrupt shots.
4. Run lightweight unit/static checks for docs-only or contract-only changes. Run Blender/MPFB2 render workflows only when Blender scripts, assets, dependencies, or render settings change.
5. Keep CI `cancel-in-progress: false` for expensive Blender jobs so a later push does not cancel a useful render.
6. Keep the 50-agent registry and department handoff status as the source of truth. A role prompt or passing unit test is not a deployed autonomous agent.
7. Keep ZF-02 rights review and ZF-50 safety/rights review as mandatory gates. Never bypass them for speed.
8. Do not merge a stacked PR until its base PRs and conflicts are resolved and required checks pass.
9. Never call a video final until actual episode shots, narration/audio, captions, master export and artifact-based QA have passed.
10. Publishing stays disabled unless the user explicitly authorizes it.

## Ten-minute episode-start reality check

A short deadline can start an approved draft only if an approved script, rendered shot files, audio/narration and an edit decision list already exist. The assembly module refuses missing clips, unapproved EDLs and overwriting an existing master. If those inputs are absent, do not fabricate a finished video from synthetic CI fixtures or a character test render. Report the exact missing production inputs and continue building them.

## What is still not operationally complete

- Seven roles remain partial: character artist, rigging specialist, motion animator, camera director, lighting artist, render pipeline engineer and asset pipeline engineer.
- The orchestrator uses an injected executor. No persistent free/local model execution provider has been connected and end-to-end verified; therefore 50 live autonomous subagents must not be claimed.
- The Blender human workflow's breathing-idle QA action is not a polished walk/action cycle.
- A complete episode needs approved script/storyboard, shot-specific assets and renders, narration/audio, captions, edit assembly and final master QA.

## User feedback and production acceptance bar (2026-12-06)

The user explicitly said they are disappointed that, after extensive instruction and project setup, the assistant's demonstrated capability still appears limited to writing a good script and making a basic 3D animated character. Do not forget or minimize this feedback.

A script plus a basic character render is not an acceptable representation of the Zackdfilms goal. Treat the recent 30-second airplane-window motion-graphics cut as a rough proof of the local edit/export path only, not as completion of the intended production pipeline. It used local 2D motion graphics and text-to-speech; it did not demonstrate photoreal Blender character animation, shot-specific 3D environments, cinematic camera movement, character acting, detailed lighting, or the target reference-video quality.

### Required quality gates before calling a future episode production-ready

- Translate the reference video's visual language into a shot-by-shot plan: framing, camera movement, pacing, cuts, character blocking, environment, lighting, motion, and sound design.
- Produce actual 3D scenes and shot-specific assets, not only a script or static hero character.
- Demonstrate character acting and usable motion (including walk/action cycles where the story requires them), with motion QA.
- Demonstrate deliberate camera animation, lighting, compositing, and render settings on the actual episode shots.
- Complete narration, sound design, captions, edit assembly, and master QA.
- Compare representative rendered frames and motion against the reference analysis; record gaps honestly.
- Label a basic animatic, 2D motion-graphics proof, or technical test as a draft/proof, never as the final Zackdfilms-quality result.

Do not ask the user to repeat this feedback. Resume from this acceptance bar and prioritize closing the seven partial visual-production roles and the missing end-to-end execution path. Never claim a capability is ready until an actual artifact and its QA evidence demonstrate it.
