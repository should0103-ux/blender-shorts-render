# Zackdfilms Blender Python Toolkit (v0.1)

This folder contains reusable Blender-side automation authored and versioned in GitHub. **The production execution target is official Blender running inside GitHub Actions runners**; there is no BlenderCloud dependency. The workflow downloads the official Blender 4.2.3 LTS Linux build, executes `bpy` scripts headlessly, saves a `.blend`, renders a PNG, validates both files, and uploads them as a GitHub Actions artifact.

## Quick start

Use a disposable project and a supported Blender installation:

```bash
blender --background --python blender/zackdfilms_scene_builder.py -- \
  --config production/shot_config.example.json \
  --report output/shot_validation.json
```

The example creates a clearly named blockout collection, simple primitive placeholders, two PBR node materials, a three-light rig, a keyframed camera move, render settings and a JSON validation report. It does **not** automatically save a .blend file, render a movie, import third-party assets, create production character topology, rig a character, or claim photorealistic quality.

## Safety and non-destructive behavior

- Does not clear the current scene or delete pre-existing objects.
- Uses a dedicated `ZF_<project>` collection and named child collections.
- Does not overwrite an existing .blend file or choose a production output path.
- Fails on unsupported primitive/light/render-engine types and invalid camera keyframe ranges.
- Use a new disposable scene for the first execution test.
- Save only to a new, user-approved output path after inspecting the result.

## Production modules planned next

1. Asset intake/import adapter with source URL, licence evidence, SHA256, file-size and import validation.
2. Geometry builders for measured props, environments and reusable modular kits.
3. PBR material/texture adapter with real image maps, color-space handling, UV checks and packed asset manifest.
4. Character/creature rigging and animation utilities with action naming, contact checks and frame sampling.
5. Camera path tools with lens, focus, easing, velocity/acceleration diagnostics and start/mid/end framing captures.
6. Lighting/lookdev presets driven by reference images and physically meaningful units.
7. Preview/final render profiles, render queue/job polling, pass configuration and output verification.
8. QA reports combining Blender scene inspection, rendered frame evidence, reference comparisons and provenance.

These are separate modules on purpose. A single huge script is difficult to test and risky to maintain. The orchestrator should compose small deterministic modules, with configuration and validation between stages.

## Current proof level

- Python syntax and JSON config can be checked in GitHub CI without Blender.
- Official Blender 4.2.3 LTS has now executed in GitHub Actions. The headless smoke test created a scene, saved a `.blend`, rendered a PNG and verified both outputs (workflow run 47513815261). This validates the runtime foundation and blockout builder only; it does not validate a realistic human character or production-quality visuals.
- This toolkit is a foundation/blockout builder, not a photorealistic asset generator by itself.
