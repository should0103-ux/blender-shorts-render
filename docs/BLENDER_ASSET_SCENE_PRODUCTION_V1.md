# Blender Asset & Scene Production Department v1

## Purpose
The third production department converts the approved pre-production blueprint into buildable, validated Blender asset and scene assembly plans. It is Blender-first and preserves the existing renderer and .blend files.

## Specialists and sequence
1. Asset Specification — stable IDs, dimensions, geometry/material slots, dependencies, provenance and acceptance checks.
2. Character Build Planner — mesh/topology, proportions, deformation zones, skeleton and validation poses.
3. Environment & Prop Build Planner — modular geometry, scale references, set dressing and interaction points.
4. Materials & Look Development Planner — reusable materials, lighting, color pipeline and render look.
5. Scene Assembly & Validation — shot-linked collections, cameras, frame ranges, FPS, resolution and readiness checks.

## Runtime
`creator_studio.production.run_production_department(approved_blueprint, agent_call, production_constraints=None)`

The injected callable has the contract `agent_call(agent_name, instructions, payload) -> JSON string`. No model provider or credentials are embedded. The blueprint must have `approval_status: "approved"`, a non-empty `shot_list` and `asset_inventory`.

## Gates
- Each specialist returns strict JSON.
- Asset IDs are stable and unique; dependencies and all downstream references must resolve.
- Dimensions, frame ranges, FPS and resolution are validated.
- Every scene has shot coverage and asset references.
- Any specialist blocker stops the pipeline.
- Successful output is `ready_for_human_approval`, not production-ready.
- Human approval is required before any Blender execution.

## Non-destructive Blender policy
This v1 produces a build plan and a handoff only. It does not create meshes, rigs, materials, cameras, scenes, render frames or modify files. Future Blender execution must run in a separate versioned output directory, preserve the existing .blend and renderer baseline, and include explicit rollback/validation.

## Known limitations
- No live LLM provider is wired.
- No Blender Python execution adapter is wired.
- No real asset creation or rendering has been executed by this department.
- Licensing/provenance checks depend on supplied source metadata; unknown status remains a blocker for external assets.
- This is orchestration/knowledge/evaluation, not model-weight fine-tuning.
