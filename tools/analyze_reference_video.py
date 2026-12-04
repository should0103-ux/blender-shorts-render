#!/usr/bin/env python3
"""Analyse reference-video camera motion and residual image motion.

Requires: opencv-python, numpy. Does not claim semantic body-joint tracking.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
import cv2
import numpy as np


def hist_distance(a, b):
    ha = cv2.calcHist([a], [0], None, [32], [0, 256])
    hb = cv2.calcHist([b], [0], None, [32], [0, 256])
    cv2.normalize(ha, ha); cv2.normalize(hb, hb)
    return float(cv2.compareHist(ha, hb, cv2.HISTCMP_BHATTACHARYYA))


def estimate_pair(a, b):
    points = cv2.goodFeaturesToTrack(a, maxCorners=350, qualityLevel=.015, minDistance=6, blockSize=7)
    matrix = None; tracked = 0; inliers = 0; residual = None
    if points is not None and len(points) >= 8:
        next_points, status, _ = cv2.calcOpticalFlowPyrLK(
            a, b, points, None, winSize=(15, 15), maxLevel=2,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 20, .03))
        old = points[status.ravel() == 1]; new = next_points[status.ravel() == 1]
        tracked = len(old)
        if tracked >= 8:
            matrix, mask = cv2.estimateAffinePartial2D(
                old.reshape(-1, 2), new.reshape(-1, 2), method=cv2.RANSAC,
                ransacReprojThreshold=2, maxIters=500, confidence=.98)
            if matrix is not None:
                inliers = int(mask.sum())
                predicted = cv2.transform(old, matrix).reshape(-1, 2)
                errors = np.linalg.norm(predicted - new.reshape(-1, 2), axis=1)
                residual = float(np.median(errors[mask.ravel() == 1])) if inliers else None
    return matrix, tracked, inliers, residual


def analyse(video: Path, output: Path, clip_id: str, residual_stride: int = 3):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS); count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if not fps or count < 2:
        raise RuntimeError("Could not read video metadata")
    small_frames = []
    while True:
        ok, frame = cap.read()
        if not ok: break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        small_frames.append(cv2.resize(gray, (240, 427), interpolation=cv2.INTER_AREA))
    cap.release()
    camera = []; residual_samples = []; cuts = []
    yy, xx = np.mgrid[0:427, 0:240].astype(np.float32)
    for index in range(1, len(small_frames)):
        previous, current = small_frames[index - 1], small_frames[index]
        distance = hist_distance(previous, current)
        matrix, tracked, inliers, reprojection = estimate_pair(previous, current)
        if matrix is None:
            dx = dy = rotation = scale = None
        else:
            dx = float(matrix[0, 2] * 2); dy = float(matrix[1, 2] * 2)
            scale = float(math.sqrt(matrix[0, 0]**2 + matrix[1, 0]**2))
            rotation = float(math.degrees(math.atan2(matrix[1, 0], matrix[0, 0])))
        confident = bool(matrix is not None and inliers >= 25 and inliers / max(1, tracked) >= .35
                         and distance < .16 and (reprojection is None or reprojection < 2.5))
        row = {"frame": index, "time_s": index / fps, "histogram_change": distance,
               "tracked_features": tracked, "affine_inliers": inliers,
               "inlier_ratio": inliers / max(1, tracked), "median_reprojection_error_analysis_px": reprojection,
               "camera_dx_source_px_frame": dx, "camera_dy_source_px_frame": dy,
               "camera_rotation_deg_frame": rotation, "camera_scale_ratio_frame": scale,
               "camera_estimate_confident": confident}
        camera.append(row)
        if distance > .18:
            cuts.append({"frame": index, "time_s": index / fps, "histogram_change": distance,
                         "tracked_features": tracked, "inlier_ratio": row["inlier_ratio"]})
        if (index - 1) % residual_stride == 0:
            flow = cv2.calcOpticalFlowFarneback(previous, current, None, .5, 2, 11, 2, 5, 1.1, 0)
            if matrix is not None:
                predicted_x = matrix[0, 0]*xx + matrix[0, 1]*yy + matrix[0, 2]
                predicted_y = matrix[1, 0]*xx + matrix[1, 1]*yy + matrix[1, 2]
                residual_flow = np.sqrt((flow[:, :, 0] - (predicted_x - xx))**2 +
                                        (flow[:, :, 1] - (predicted_y - yy))**2)
                p50, p90, p99 = np.percentile(residual_flow[8:-8, 8:-8], [50, 90, 99])
                stats = [float(p50), float(p90), float(p99)]
            else:
                stats = [None, None, None]
            residual_samples.append({"frame": index, "time_s": index / fps,
                "residual_motion_p50_analysis_px_frame": stats[0],
                "residual_motion_p90_analysis_px_frame": stats[1],
                "residual_motion_p99_analysis_px_frame": stats[2],
                "camera_estimate_available": matrix is not None})
    result = {"clip_id": clip_id, "source": {"duration_seconds": count/fps, "fps": fps,
              "width": width, "height": height, "frame_count": count},
              "method": {"camera": "Lucas-Kanade tracked image features plus RANSAC partial-affine transform, at 240x427; translation rescaled to source pixels",
              "cuts": "32-bin grayscale histogram Bhattacharyya distance >0.18 is a candidate, not proof",
              "residual_motion": "Farneback optical flow sampled every residual_stride frames after subtracting affine global motion; includes subjects, props, parallax and occlusion",
              "confidence": "high-confidence camera estimate requires >=25 tracks, >=0.35 inlier ratio, histogram distance <0.16 and median reprojection error <2.5 analysis pixels",
              "limitation": "Global affine fit is not guaranteed to be pure camera motion because there is no semantic static-background mask. No world-unit speed or body-joint track is inferred."},
              "camera_per_frame": camera, "residual_motion_samples": residual_samples, "cut_candidates": cuts}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path); parser.add_argument("output", type=Path)
    parser.add_argument("--clip-id", default="reference_clip")
    parser.add_argument("--residual-stride", type=int, default=3)
    args = parser.parse_args()
    data = analyse(args.video, args.output, args.clip_id, args.residual_stride)
    print(json.dumps({"clip_id": data["clip_id"], "frames": data["source"]["frame_count"],
                      "camera_pairs": len(data["camera_per_frame"]),
                      "residual_samples": len(data["residual_motion_samples"]),
                      "cut_candidates": len(data["cut_candidates"])}, indent=2))
