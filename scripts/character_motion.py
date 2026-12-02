"""Reusable, reference-driven character motion helpers for Blender Shorts.

The supplied reference clips rely on visible action, not root translation alone:
walking with alternating gait, hand/prop interaction, first-person hand motion,
animal gait/head/jaw motion, and action-motivated camera moves.

This module is intentionally rig-agnostic: pass explicit pose-bone names from the
imported GLB. It does not silently guess a rig's local axes; bone axes differ by
asset and must be mapped/previewed once per character.
"""
import math
import bpy
from mathutils import Euler, Vector


def _pose_bone(armature, name):
    if not armature or armature.type != "ARMATURE":
        raise TypeError("Expected an Armature object")
    if not name:
        return None
    return armature.pose.bones.get(name)


def _key_rotation(armature, bone_name, frame, euler_xyz):
    bone = _pose_bone(armature, bone_name)
    if bone is None:
        return False
    bone.rotation_mode = "XYZ"
    bone.rotation_euler = Euler(tuple(euler_xyz), "XYZ")
    bone.keyframe_insert(data_path="rotation_euler", frame=int(frame), group=bone.name)
    return True


def _smooth_action(action):
    if not action:
        return
    # Blender 4.x legacy action curves. Blender 4.4+ may use layered actions;
    # keyframe interpolation is still set on newly inserted points where exposed.
    try:
        for fc in action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "BEZIER"
                key.handle_left_type = "AUTO_CLAMPED"
                key.handle_right_type = "AUTO_CLAMPED"
    except (AttributeError, TypeError):
        pass


def animate_root_path(obj, points, interpolation="BEZIER"):
    """Key object/root through [(frame, (x,y,z), (rx,ry,rz)), ...]."""
    if obj is None:
        raise ValueError("Root object is required")
    if len(points) < 2:
        raise ValueError("At least two path keys are required")
    obj.rotation_mode = "XYZ"
    for frame, location, rotation in points:
        obj.location = Vector(location)
        obj.rotation_euler = Euler(rotation, "XYZ")
        obj.keyframe_insert(data_path="location", frame=int(frame), group=obj.name)
        obj.keyframe_insert(data_path="rotation_euler", frame=int(frame), group=obj.name)
    try:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = interpolation
                key.handle_left_type = "AUTO_CLAMPED"
                key.handle_right_type = "AUTO_CLAMPED"
    except (AttributeError, TypeError):
        pass


def humanoid_walk(armature, bones, frame_start, frame_end, cycle_frames=24,
                 stride=0.48, arm_swing=0.42, torso_bob=0.035):
    """Build a repeatable walk cycle using a supplied semantic bone map.

    bones keys: pelvis, left_thigh, right_thigh, left_shin, right_shin,
    left_foot, right_foot, left_upper_arm, right_upper_arm, spine.
    Values are exact pose-bone names. Use the rig's local X axis convention;
    adjust signs/angles after a preview render.
    """
    required = ("left_thigh", "right_thigh")
    missing = [k for k in required if not _pose_bone(armature, bones.get(k))]
    if missing:
        raise ValueError("Walk map missing usable bones: " + ", ".join(missing))

    roles = {
        "left_thigh": lambda p: (stride * math.sin(p), 0, 0),
        "right_thigh": lambda p: (-stride * math.sin(p), 0, 0),
        "left_shin": lambda p: (max(0, -0.65 * math.sin(p)) * stride, 0, 0),
        "right_shin": lambda p: (max(0, 0.65 * math.sin(p)) * stride, 0, 0),
        "left_foot": lambda p: (-0.18 * math.sin(p), 0, 0),
        "right_foot": lambda p: (0.18 * math.sin(p), 0, 0),
        "left_upper_arm": lambda p: (-arm_swing * math.sin(p), 0, 0),
        "right_upper_arm": lambda p: (arm_swing * math.sin(p), 0, 0),
        "spine": lambda p: (0, 0, 0.025 * math.sin(2 * p)),
        "pelvis": lambda p: (0, 0, torso_bob * (1 - math.cos(2 * p))),
    }
    step = max(2, int(cycle_frames / 4))
    frame = int(frame_start)
    while frame <= int(frame_end) + cycle_frames:
        phase = ((frame - frame_start) / cycle_frames) * math.tau
        for role, fn in roles.items():
            name = bones.get(role)
            if name:
                _key_rotation(armature, name, frame, fn(phase))
        frame += step
    try:
        _smooth_action(armature.animation_data.action)
    except AttributeError:
        pass


def animate_eating(armature, bones, frame_start, reach_frame, bite_frame,
                   chew_end_frame, return_frame):
    """Animate spoon/food to mouth, head/jaw reaction, chew, then lower hand.

    bones exact names: upper_arm, forearm, hand, neck, jaw. Optional forearm,
    neck, jaw can be omitted if absent; upper_arm and hand are expected.
    Values are generic local Euler poses; tune once to the model's rig.
    """
    keys = [
        (frame_start,      (0.0, 0.0, 0.0), (0, 0, 0), (0, 0, 0)),
        (reach_frame,      (-0.72, 0.0, 0.0), (0.48, 0.0, 0.0), (0.08, 0, 0)),
        (bite_frame,       (-0.88, 0.0, 0.0), (0.58, 0.0, 0.0), (0.12, 0, 0)),
        (bite_frame + 3,   (-0.82, 0.0, 0.0), (0.52, 0.0, 0.0), (0.02, 0, 0)),
        (chew_end_frame,   (-0.80, 0.0, 0.0), (0.50, 0.0, 0.0), (0.04, 0, 0)),
        (return_frame,     (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0, 0, 0)),
    ]
    for frame, upper, fore, head in keys:
        if bones.get("upper_arm"):
            _key_rotation(armature, bones["upper_arm"], frame, upper)
        if bones.get("forearm"):
            _key_rotation(armature, bones["forearm"], frame, fore)
        if bones.get("hand"):
            _key_rotation(armature, bones["hand"], frame, (0.0, 0.0, 0.12 if frame in (reach_frame, bite_frame) else 0.0))
        if bones.get("neck"):
            _key_rotation(armature, bones["neck"], frame, head)
        if bones.get("jaw"):
            open_angle = 0.28 if frame in (bite_frame, bite_frame + 3) else 0.06
            _key_rotation(armature, bones["jaw"], frame, (open_angle, 0, 0))
    try:
        _smooth_action(armature.animation_data.action)
    except AttributeError:
        pass


def animate_ant_gait(armature, leg_bones, frame_start, frame_end,
                     cycle_frames=10, amplitude=0.55):
    """Alternating six-leg insect gait. leg_bones is ordered front/mid/rear per side."""
    if len(leg_bones) < 6:
        raise ValueError("Provide six leg pose-bone names")
    frame = int(frame_start)
    while frame <= int(frame_end) + cycle_frames:
        phase = ((frame - frame_start) / cycle_frames) * math.tau
        for i, name in enumerate(leg_bones[:6]):
            side_phase = phase + (math.pi if i % 2 else 0.0)
            lift = amplitude * math.sin(side_phase)
            swing = amplitude * math.cos(side_phase)
            _key_rotation(armature, name, frame, (swing, lift * 0.25, lift))
        frame += max(2, int(cycle_frames / 6))
    try:
        _smooth_action(armature.animation_data.action)
    except AttributeError:
        pass


def animate_prop_path(obj, keys):
    """Animate a held prop with [(frame, location, rotation_xyz), ...].

    Match these transforms to the hand's world-space trajectory during the
    contact interval. This makes pickup, hand-to-mouth, stir, release and drop
    actions explicit rather than leaving props static in the scene.
    """
    animate_root_path(obj, keys)


def animate_head_reaction(armature, head_bone, frame_start, frame_peak,
                          frame_settle, turn_angle=0.35, tilt_angle=0.18):
    """Quick look/reaction beat commonly used before a reveal or cut."""
    _key_rotation(armature, head_bone, frame_start, (0, 0, 0))
    _key_rotation(armature, head_bone, frame_peak, (tilt_angle, 0, turn_angle))
    _key_rotation(armature, head_bone, frame_settle, (0, 0, 0))
    try:
        _smooth_action(armature.animation_data.action)
    except AttributeError:
        pass
