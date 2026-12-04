# Per-frame pose and camera analysis

## Setup
Install the optional dependencies:

```bash
python -m pip install -r requirements-pose-analysis.txt
```

Download the official MediaPipe Pose Landmarker Lite model bundle from Google's documented model distribution and save it locally as `models/pose_landmarker_lite.task`. The model is a separate asset and is not committed to this repository.

Official documentation: https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker

## Run on a reference clip

```bash
python tools/analyze_reference_pose.py input.mp4 models/pose_landmarker_lite.task output/pose_tracks.json --num-poses 5
```

The analyzer processes decoded frames sequentially in VIDEO mode (no intentional frame skipping), exports 33 landmarks per detected person, provisional identity tracks, per-joint image-space velocity and background-only camera estimates using person segmentation masks.

## Interpretation rules
- Joint velocity is in source-image pixels/second, not metres/second.
- MediaPipe's per-person world landmarks are relative pose estimates; they are not global scene coordinates or calibrated travel speed.
- Greedy centroid identity association can switch IDs during crossings or occlusions. Treat IDs as provisional and inspect confidence.
- Camera estimates use features outside segmentation masks, reducing foreground contamination; parallax, moving background objects and mask errors can still affect them.
- Low-confidence/occluded landmarks must not be used as precise motion evidence.
- Pose detection is not motion-capture ground truth. For small/occluded hands or subtle facial action, use a dedicated hand/face model and mark missing evidence honestly.

The model file is intentionally excluded from git; follow the official model licence and keep the asset in local model storage.

The output also includes MediaPipe's 3D hip-relative joint coordinates and frame-to-frame relative joint velocities. Those values are in the model's local hip-centred coordinate system: they describe pose articulation, not the character's global travel through the scene. Use the image-space tracks for screen motion and the hip-relative tracks for articulation; compare them rather than conflating them.

For a reproducible local model setup, download the Lite bundle from the official distribution URL:
`https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task`
