# Zackdfilms Blender Python Toolkit — modular v0.2

This package is Blender-side bpy automation. GitHub is the development, source-control and static-CI layer. A Blender installation is required for scene operations and rendering.

## Modules
- common.py: safe naming, collections, transforms and aim helpers.
- geometry.py: measured blockout boxes and secondary cylindrical details.
- materials.py: Principled BSDF materials and image texture loading with explicit color space.
- asset_intake.py: local allowlisted GLB/GLTF/FBX import with path containment, SHA256 and licence metadata checks. It does not download files or unpack archives.
- animation.py: transform keyframes, interpolation helper and a basic skeleton template. This is not a finished production character rig; topology, skin weights, corrective shapes, facial controls and retargeting require character-specific work.
- camera.py: keyed camera paths and average segment translation diagnostics. These are not calibrated camera telemetry.
- lighting.py: area/point/sun/spot rigs and world background.
- rendering.py: preview/review/final profiles and verified still output without overwriting an existing file.
- qa.py: technical scene checks and JSON report. Visual quality still requires image comparison and human review.
- pipeline.py: opt-in staged orchestrator with per-stage pass/fail boundaries.

## Safety
Use a disposable scene first. Asset import only accepts files under an explicitly approved local directory, with SHA256 matching the manifest and a non-placeholder licence field. No arbitrary scripts are executed from assets. Existing scene objects are not cleared. Render output refuses to overwrite an existing file. Save Blender project files only to new, approved paths.

## Blender execution
Run Blender's bundled Python with the repository root on the script path. Example config is production/blender_pipeline.example.json. Exact import operator/API compatibility must be tested against the connected Blender version. Blender 4.4+ Action API differences are fail-closed where the legacy FCurve interface is unavailable.

## Verification boundary
GitHub CI can compile scripts and validate JSON without Blender. It cannot prove scene appearance, importer compatibility, skin-weight quality or photorealistic render quality. Those require live Blender tests and rendered evidence.
