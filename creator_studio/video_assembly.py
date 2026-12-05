"""Free local FFmpeg assembly for approved rendered shots.

This module assembles existing rendered clips; it does not generate scenes, audio,
or narration. It never overwrites an existing master and never publishes anything.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


@dataclass
class AssemblyResult:
    status: str
    output_path: str | None = None
    command: list[str] | None = None
    errors: list[str] | None = None


def validate_edit_decision_list(edl: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    shots = edl.get("shots")
    if not isinstance(shots, list) or not shots:
        return ["EDL must contain a non-empty shots list"]
    ids: set[str] = set()
    for index, shot in enumerate(shots):
        if not isinstance(shot, dict):
            errors.append(f"shot {index} must be an object")
            continue
        shot_id = shot.get("shot_id")
        if not isinstance(shot_id, str) or not shot_id.strip() or shot_id in ids:
            errors.append(f"shot {index} must have a unique non-empty shot_id")
        ids.add(str(shot_id))
        path = shot.get("render_path")
        if not isinstance(path, str) or not path.strip():
            errors.append(f"shot {shot_id} missing render_path")
        start, end = shot.get("source_in", 0), shot.get("source_out")
        if not isinstance(start, (int, float)) or start < 0:
            errors.append(f"shot {shot_id} has invalid source_in")
        if not isinstance(end, (int, float)) or end is None or end <= start:
            errors.append(f"shot {shot_id} has invalid source_out")
    return errors


def build_ffmpeg_command(
    clip_paths: Sequence[str],
    output_path: str,
    *,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    audio_path: str | None = None,
    clip_ranges: Sequence[tuple[float, float]] | None = None,
) -> list[str]:
    if not clip_paths:
        raise ValueError("At least one rendered clip is required")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("Output dimensions and FPS must be positive")
    args = ["ffmpeg", "-hide_banner", "-y"]
    for path in clip_paths:
        args += ["-i", str(path)]
    audio_index = None
    if audio_path:
        audio_index = len(clip_paths)
        args += ["-i", str(audio_path)]
    if clip_ranges is not None and len(clip_ranges) != len(clip_paths):
        raise ValueError("clip_ranges must match clip_paths length")
    filters: list[str] = []
    labels: list[str] = []
    for i in range(len(clip_paths)):
        label = f"v{i}"
        trim = ""
        if clip_ranges is not None:
            start, end = clip_ranges[i]
            if start < 0 or end <= start:
                raise ValueError("Every clip range must have end > start >= 0")
            trim = f"trim=start={start}:end={end},setpts=PTS-STARTPTS,"
        filters.append(
            f"[{i}:v]{trim}scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},"
            f"setsar=1,format=yuv420p[{label}]"
        )
        labels.append(f"[{label}]")
    filters.append("".join(labels) + f"concat=n={len(clip_paths)}:v=1:a=0[vout]")
    args += ["-filter_complex", ";".join(filters), "-map", "[vout]"]
    if audio_index is not None:
        args += ["-map", f"{audio_index}:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        args += ["-an"]
    args += ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
             "-movflags", "+faststart", "-r", str(fps), str(output_path)]
    return args


def assemble_approved_edl(
    edl: dict[str, Any],
    output_path: str,
    *,
    audio_path: str | None = None,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    runner=subprocess.run,
    ffmpeg_path: str | None = None,
) -> AssemblyResult:
    """Render an approved EDL using FFmpeg; output is immutable once created."""
    if edl.get("approval_status") != "approved":
        return AssemblyResult("blocked", errors=["EDL approval_status must be approved"])
    errors = validate_edit_decision_list(edl)
    if errors:
        return AssemblyResult("needs_revision", errors=errors)
    target = Path(output_path).expanduser().resolve()
    if target.exists():
        return AssemblyResult("blocked", errors=["Refusing to overwrite existing output"])
    clips = [Path(s["render_path"]).expanduser().resolve() for s in edl["shots"]]
    missing = [str(p) for p in clips if not p.is_file()]
    if missing:
        return AssemblyResult("blocked", errors=["Missing rendered clips: " + ", ".join(missing)])
    if audio_path and not Path(audio_path).expanduser().is_file():
        return AssemblyResult("blocked", errors=[f"Missing audio file: {audio_path}"])
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        return AssemblyResult("blocked", errors=["FFmpeg executable is not installed"])
    command = build_ffmpeg_command([str(p) for p in clips], str(target),
                                   width=width, height=height, fps=fps, audio_path=audio_path,
                                   clip_ranges=[(float(s.get("source_in", 0)), float(s["source_out"])) for s in edl["shots"]])
    command[0] = executable
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        completed = runner(command, check=False, capture_output=True, text=True)
    except OSError as exc:
        return AssemblyResult("blocked", command, errors=[str(exc)])
    if completed.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        detail = (completed.stderr or "FFmpeg did not create a non-empty output")[-4000:]
        return AssemblyResult("needs_revision", command=command, errors=[detail])
    return AssemblyResult("assembled", output_path=str(target), command=command, errors=[])


def write_assembly_report(result: AssemblyResult, report_path: str) -> None:
    path = Path(report_path)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite report: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "status": result.status, "output_path": result.output_path,
        "command": result.command, "errors": result.errors or [],
    }, indent=2) + "\\n", encoding="utf-8")
