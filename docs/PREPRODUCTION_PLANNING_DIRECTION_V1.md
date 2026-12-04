# Pre-production, Planning & Direction Department v1

## Purpose
The second Zackdfilms department converts an approved script into a production blueprint before 3D modeling, animation, rendering or editing.

## Specialist sequence
1. Script Breakdown — maps every approved beat into timed scenes without rewriting narration.
2. Visual Direction — defines the original visual bible: art direction, palette, materials, lighting, environments, camera and continuity rules.
3. Asset Breakdown — inventories reusable Blender assets, dependencies, complexity, priority and licensing checks.
4. Shot Planning — creates a timed shot list with framing, lens, camera movement, action, asset references and accuracy labels.
5. Continuity Review — checks coverage, timing, asset references, continuity, feasibility and creates an ordered production handoff.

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
