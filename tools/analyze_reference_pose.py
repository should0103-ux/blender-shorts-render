#!/usr/bin/env python3
"""Per-frame multi-person pose, joint-motion and background-camera analysis.

Install mediapipe and provide the official Pose Landmarker .task model.
No world-space velocity is inferred from monocular video.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
from typing import Any
import cv2
import numpy as np

JOINT_NAMES = [
 "nose","left_eye_inner","left_eye","left_eye_outer","right_eye_inner","right_eye","right_eye_outer",
 "left_ear","right_ear","mouth_left","mouth_right","left_shoulder","right_shoulder","left_elbow",
 "right_elbow","left_wrist","right_wrist","left_pinky","right_pinky","left_index","right_index",
 "left_thumb","right_thumb","left_hip","right_hip","left_knee","right_knee","left_ankle",
 "right_ankle","left_heel","right_heel","left_foot_index","right_foot_index"
]

def _centroid(landmarks):
    pts=[(p.x,p.y) for p in landmarks if getattr(p,"visibility",1.0) >= .25]
    if not pts: return None
    return [float(np.mean([p[0] for p in pts])),float(np.mean([p[1] for p in pts]))]

def _assign_ids(poses, tracks, next_id, max_distance=.22):
    """Greedy centroid association; IDs are provisional across crossings/occlusions."""
    candidates=[]
    for i,pose in enumerate(poses):
        c=_centroid(pose)
        if c is None: continue
        for tid,old in tracks.items():
            d=float(np.linalg.norm(np.asarray(c)-np.asarray(old["centroid"])))
            if d <= max_distance: candidates.append((d,i,tid,c))
    used_pose=set(); used_track=set(); assigned={}
    for _,i,tid,c in sorted(candidates):
        if i not in used_pose and tid not in used_track:
            assigned[i]=tid; used_pose.add(i); used_track.add(tid)
    for i,pose in enumerate(poses):
        c=_centroid(pose)
        if c is None: continue
        if i not in assigned:
            assigned[i]=next_id; next_id+=1
        tracks[assigned[i]]={"centroid":c,"last_seen_frame":None}
    return assigned,next_id

def _camera_from_background(prev_gray, gray, prev_mask, curr_mask, source_scale):
    # Exclude person segmentation masks from both frames, then fit background features.
    valid=cv2.bitwise_not(cv2.bitwise_or(prev_mask,curr_mask))
    valid=cv2.erode(valid,np.ones((9,9),np.uint8),iterations=1)
    points=cv2.goodFeaturesToTrack(prev_gray,maxCorners=500,qualityLevel=.01,minDistance=5,mask=valid)
    if points is None or len(points)<12: return {"available":False,"reason":"insufficient_background_features"}
    nxt,status,_=cv2.calcOpticalFlowPyrLK(prev_gray,gray,points,None,winSize=(21,21),maxLevel=3)
    old=points[status.ravel()==1]; new=nxt[status.ravel()==1]
    if len(old)<12: return {"available":False,"reason":"insufficient_tracked_background_features"}
    mat,inliers=cv2.estimateAffinePartial2D(old.reshape(-1,2),new.reshape(-1,2),method=cv2.RANSAC,ransacReprojThreshold=2.0,maxIters=1000,confidence=.99)
    if mat is None: return {"available":False,"reason":"ransac_failed"}
    count=int(inliers.sum()); ratio=count/max(1,len(old))
    pred=cv2.transform(old,mat).reshape(-1,2)
    err=np.linalg.norm(pred-new.reshape(-1,2),axis=1)
    med=float(np.median(err[inliers.ravel()==1])) if count else None
    scale=math.sqrt(mat[0,0]**2+mat[1,0]**2)
    return {"available":True,"confidence":"high" if count>=25 and ratio>=.45 and med is not None and med<2 else "low",
      "background_features":int(len(old)),"inliers":count,"inlier_ratio":ratio,
      "median_reprojection_error_analysis_px":med,
      "camera_dx_source_px_frame":float(mat[0,2]*source_scale),
      "camera_dy_source_px_frame":float(mat[1,2]*source_scale),
      "camera_rotation_deg_frame":float(math.degrees(math.atan2(mat[1,0],mat[0,0]))),
      "camera_scale_ratio_frame":float(scale),
      "note":"Image-space background transform; not calibrated physical camera speed."}

def analyse(video:Path, model:Path, output:Path, num_poses=5):
    try:
        import mediapipe as mp
    except ImportError as exc:
        raise RuntimeError("Install mediapipe to run pose tracking: pip install mediapipe") from exc
    if not model.is_file(): raise FileNotFoundError(f"Pose Landmarker model not found: {model}")
    cap=cv2.VideoCapture(str(video))
    fps=float(cap.get(cv2.CAP_PROP_FPS)); count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if fps<=0 or count<=0: raise RuntimeError("Could not read video metadata")
    options=mp.tasks.vision.PoseLandmarkerOptions(
      base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
      running_mode=mp.tasks.vision.RunningMode.VIDEO,num_poses=num_poses,
      min_pose_detection_confidence=.45,min_pose_presence_confidence=.45,
      min_tracking_confidence=.45,output_segmentation_masks=True)
    rows=[]; camera=[]; tracks={}; next_id=1; prev_gray=None; prev_mask=None
    source_scale=width/240.0
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
      frame_index=0
      while True:
        ok,bgr=cap.read()
        if not ok: break
        h,w=bgr.shape[:2]
        rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
        small=cv2.resize(rgb,(240,round(h*240/w)),interpolation=cv2.INTER_AREA)
        gray=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
        timestamp_ms=round(frame_index*1000/fps)
        result=landmarker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),timestamp_ms)
        person_mask=np.zeros(gray.shape,np.uint8)
        if result.segmentation_masks:
          for seg in result.segmentation_masks:
            arr=seg.numpy_view()
            arr=cv2.resize(arr,(gray.shape[1],gray.shape[0]),interpolation=cv2.INTER_LINEAR)
            person_mask[arr>.25]=255
        pose_list=result.pose_landmarks or []
        assigned,next_id=_assign_ids(pose_list,tracks,next_id)
        detections=[]
        for pose_i,landmarks in enumerate(pose_list):
          tid=assigned.get(pose_i)
          joints=[]
          for j,lm in enumerate(landmarks):
            joints.append({"name":JOINT_NAMES[j] if j<len(JOINT_NAMES) else f"joint_{j}",
              "x_px":float(lm.x*w),"y_px":float(lm.y*h),"z_relative":float(lm.z),
              "visibility":float(getattr(lm,"visibility",0.0)),
              "presence":float(getattr(lm,"presence",0.0))})
          world_pose=(result.pose_world_landmarks[pose_i] if result.pose_world_landmarks and pose_i < len(result.pose_world_landmarks) else [])
          world_joints=[]
          for j,lm in enumerate(world_pose):
            world_joints.append({"name":JOINT_NAMES[j] if j<len(JOINT_NAMES) else f"joint_{j}",
              "x_relative_m":float(lm.x),"y_relative_m":float(lm.y),"z_relative_m":float(lm.z),
              "visibility":float(getattr(lm,"visibility",0.0))})
          detections.append({"track_id":tid,"centroid_normalized":_centroid(landmarks),
            "joints":joints,"hip_relative_world_joints":world_joints})
        if prev_gray is not None:
          camera.append({"frame":frame_index,"time_s":frame_index/fps,
            **_camera_from_background(prev_gray,gray,prev_mask,person_mask,source_scale)})
        for tid in assigned.values():
          tracks[tid]["last_seen_frame"]=frame_index
        rows.append({"frame":frame_index,"time_s":frame_index/fps,"people":detections})
        prev_gray=gray; prev_mask=person_mask; frame_index+=1
    cap.release()
    # Calculate joint velocities only across adjacent frames with same provisional track ID.
    lookup={}
    for row in rows:
      for person in row["people"]:
        for joint in person["joints"]:
          lookup[(person["track_id"],joint["name"],row["frame"])]=(joint,row["time_s"])
    velocity_rows=[]
    for (tid,name,frame),(joint,t) in lookup.items():
      prior=lookup.get((tid,name,frame-1))
      if not prior: continue
      old,old_t=prior; dt=t-old_t
      if dt<=0: continue
      dx=joint["x_px"]-old["x_px"]; dy=joint["y_px"]-old["y_px"]
      conf=min(joint["visibility"],old["visibility"])
      velocity_rows.append({"track_id":tid,"joint":name,"frame":frame,"time_s":t,
        "vx_px_s":dx/dt,"vy_px_s":dy/dt,"speed_px_s":math.hypot(dx,dy)/dt,
        "confidence":conf,"valid":conf>=.5})
    world_lookup={}
    for row in rows:
      for person in row["people"]:
        for joint in person["hip_relative_world_joints"]:
          world_lookup[(person["track_id"],joint["name"],row["frame"])]=(joint,row["time_s"])
    world_velocity_rows=[]
    for (tid,name,frame),(joint,t) in world_lookup.items():
      prior=world_lookup.get((tid,name,frame-1))
      if not prior: continue
      old,old_t=prior; dt=t-old_t
      if dt<=0: continue
      dx=joint["x_relative_m"]-old["x_relative_m"]
      dy=joint["y_relative_m"]-old["y_relative_m"]
      dz=joint["z_relative_m"]-old["z_relative_m"]
      conf=min(joint["visibility"],old["visibility"])
      world_velocity_rows.append({"track_id":tid,"joint":name,"frame":frame,"time_s":t,
        "vx_relative_m_s":dx/dt,"vy_relative_m_s":dy/dt,"vz_relative_m_s":dz/dt,
        "relative_speed_m_s":math.sqrt(dx*dx+dy*dy+dz*dz)/dt,
        "confidence":conf,"valid":conf>=.5,
        "coordinate_warning":"Hip-relative model coordinates; not global scene motion or calibrated character travel speed."})
    result={"clip_id":video.stem,"source":{"path":video.name,"duration_seconds":count/fps,
      "fps":fps,"width":width,"height":height,"frame_count":count},
      "pose_method":"MediaPipe Pose Landmarker VIDEO mode, multi-pose, segmentation masks; centroid association IDs are provisional.",
      "camera_method":"RANSAC affine transform fitted only to features outside previous/current person masks.",
      "velocity_units":"source image pixels per second; not metres per second.",
      "identity_warning":"Greedy centroid IDs can switch at crossings or long occlusions; inspect confidence and gaps.",
      "frames":rows,"camera_per_frame":camera,"joint_velocity_per_frame":velocity_rows,
      "hip_relative_world_joint_velocity_per_frame":world_velocity_rows}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")
    return {"frames":len(rows),"pose_detections":sum(len(x["people"]) for x in rows),
      "camera_pairs":len(camera),"joint_velocity_samples":len(velocity_rows)}

if __name__=="__main__":
 p=argparse.ArgumentParser()
 p.add_argument("video",type=Path); p.add_argument("model",type=Path); p.add_argument("output",type=Path)
 p.add_argument("--num-poses",type=int,default=5)
 a=p.parse_args(); print(json.dumps(analyse(a.video,a.model,a.output,num_poses=a.num_poses),indent=2))
