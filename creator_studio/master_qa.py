"""Artifact-based FFprobe validation for final MP4 masters."""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class MasterQAResult:
    status: str
    report: dict[str, Any]
    errors: list[str]


def _rate(value: str) -> float:
    try:
        numerator, denominator = value.split("/", 1)
        return float(numerator) / float(denominator)
    except (ValueError, ZeroDivisionError, AttributeError):
        return 0.0


def validate_probe_data(data: dict[str, Any], *, width: int = 1080, height: int = 1920,
                        fps: float = 30, min_duration: float = 0,
                        max_duration: float | None = None, require_audio: bool = True) -> list[str]:
    errors: list[str] = []
    streams = data.get("streams")
    if not isinstance(streams, list):
        return ["ffprobe result missing streams"]
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None:
        errors.append("master has no video stream")
    else:
        if video.get("codec_name") != "h264":
            errors.append("video codec must be H.264")
        if video.get("width") != width or video.get("height") != height:
            errors.append(f"video dimensions must be {width}x{height}")
        actual_fps = _rate(video.get("avg_frame_rate", "0/1"))
        if abs(actual_fps - fps) > 0.05:
            errors.append(f"video FPS must be approximately {fps}")
    if require_audio and audio is None:
        errors.append("master is missing required audio")
    if audio and audio.get("codec_name") not in {"aac", "mp3", "opus", "pcm_s16le"}:
        errors.append("audio codec is not in the approved delivery set")
    try:
        duration = float(data.get("format", {}).get("duration", 0))
    except (TypeError, ValueError):
        duration = 0
    if duration <= 0 or duration < min_duration:
        errors.append("master duration is missing or below minimum")
    if max_duration is not None and duration > max_duration:
        errors.append("master duration exceeds maximum")
    return errors


def inspect_master(path: str, *, width: int = 1080, height: int = 1920, fps: float = 30,
                   min_duration: float = 0, max_duration: float | None = None,
                   require_audio: bool = True, runner=subprocess.run,
                   ffprobe_path: str | None = None) -> MasterQAResult:
    target = Path(path).expanduser().resolve()
    if not target.is_file() or target.stat().st_size == 0:
        return MasterQAResult("blocked", {}, ["master file is missing or empty"])
    executable = ffprobe_path or shutil.which("ffprobe")
    if not executable:
        return MasterQAResult("blocked", {}, ["FFprobe executable is not installed"])
    command = [executable, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(target)]
    try:
        result = runner(command, check=False, capture_output=True, text=True)
    except OSError as exc:
        return MasterQAResult("blocked", {}, [str(exc)])
    if result.returncode != 0:
        return MasterQAResult("needs_revision", {}, [(result.stderr or "ffprobe failed")[-4000:]])
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return MasterQAResult("needs_revision", {}, [f"invalid ffprobe JSON: {exc}"])
    errors = validate_probe_data(data, width=width, height=height, fps=fps,
                                 min_duration=min_duration, max_duration=max_duration,
                                 require_audio=require_audio)
    return MasterQAResult("pass" if not errors else "needs_revision", data, errors)
