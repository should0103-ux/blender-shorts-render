"""Free FFmpeg audio-bed mixer for supplied, rights-cleared stems."""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class AudioMixResult:
    status: str
    output_path: str | None = None
    command: list[str] | None = None
    errors: list[str] | None = None


def validate_audio_plan(plan: dict[str, Any]) -> list[str]:
    stems = plan.get("stems")
    if not isinstance(stems, list) or not stems:
        return ["audio plan requires a non-empty stems list"]
    errors: list[str] = []
    ids: set[str] = set()
    for i, stem in enumerate(stems):
        if not isinstance(stem, dict):
            errors.append(f"stem {i} must be an object")
            continue
        ident = stem.get("stem_id")
        if not isinstance(ident, str) or not ident.strip() or ident in ids:
            errors.append(f"stem {i} requires a unique stem_id")
        ids.add(str(ident))
        if stem.get("role") not in {"voice", "music", "sfx", "ambience"}:
            errors.append(f"stem {ident} has unsupported role")
        gain = stem.get("gain_db", 0)
        delay = stem.get("delay_ms", 0)
        if not isinstance(gain, (int, float)) or not -30 <= gain <= 12:
            errors.append(f"stem {ident} gain_db must be between -30 and 12")
        if not isinstance(delay, int) or delay < 0 or delay > 600000:
            errors.append(f"stem {ident} delay_ms must be an integer from 0 to 600000")
        if not isinstance(stem.get("path"), str) or not stem["path"].strip():
            errors.append(f"stem {ident} requires a path")
    return errors


def build_audio_mix_command(stems: list[dict[str, Any]], output_path: str) -> list[str]:
    if not stems:
        raise ValueError("At least one audio stem is required")
    args = ["ffmpeg", "-hide_banner", "-n"]
    for stem in stems:
        args += ["-i", str(stem["path"])]
    filters = []
    labels = []
    for i, stem in enumerate(stems):
        label = f"a{i}"
        gain = float(stem.get("gain_db", 0))
        delay = int(stem.get("delay_ms", 0))
        filters.append(
            f"[{i}:a]aresample=48000,volume={gain}dB,"
            f"adelay={delay}|{delay}[{label}]"
        )
        labels.append(f"[{label}]")
    filters.append("".join(labels) +
                   f"amix=inputs={len(stems)}:duration=longest:dropout_transition=0,"
                   "alimiter=limit=0.95[aout]")
    args += ["-filter_complex", ";".join(filters), "-map", "[aout]",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-movflags", "+faststart", str(output_path)]
    return args


def mix_audio_plan(plan: dict[str, Any], output_path: str, *, runner=subprocess.run,
                   ffmpeg_path: str | None = None) -> AudioMixResult:
    if plan.get("approval_status") != "approved":
        return AudioMixResult("blocked", errors=["audio plan must be approved"])
    errors = validate_audio_plan(plan)
    if errors:
        return AudioMixResult("needs_revision", errors=errors)
    target = Path(output_path).expanduser().resolve()
    if target.exists():
        return AudioMixResult("blocked", errors=["Refusing to overwrite existing audio mix"])
    stems = plan["stems"]
    missing = [str(s["path"]) for s in stems if not Path(s["path"]).expanduser().is_file()]
    if missing:
        return AudioMixResult("blocked", errors=["Missing audio stems: " + ", ".join(missing)])
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        return AudioMixResult("blocked", errors=["FFmpeg executable is not installed"])
    command = build_audio_mix_command(stems, str(target))
    command[0] = executable
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        completed = runner(command, check=False, capture_output=True, text=True)
    except OSError as exc:
        return AudioMixResult("blocked", command=command, errors=[str(exc)])
    if completed.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        return AudioMixResult("needs_revision", command=command,
                              errors=[(completed.stderr or "No audio output generated")[-4000:]])
    return AudioMixResult("mixed", str(target), command, [])
