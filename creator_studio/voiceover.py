"""Normalize supplied voice recordings with free FFmpeg loudness processing."""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VoiceoverResult:
    status: str
    output_path: str | None = None
    command: list[str] | None = None
    errors: list[str] | None = None


def build_voiceover_command(input_path: str, output_path: str, *, target_lufs: float = -16.0,
                            true_peak: float = -1.5) -> list[str]:
    if not -24 <= target_lufs <= -12 or not -3 <= true_peak <= -0.5:
        raise ValueError("voice loudness targets are outside the safe delivery range")
    return [
        "ffmpeg", "-hide_banner", "-n", "-i", str(input_path),
        "-af", f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", str(output_path),
    ]


def normalize_voiceover(input_path: str, output_path: str, *, target_lufs: float = -16.0,
                        true_peak: float = -1.5, runner=subprocess.run,
                        ffmpeg_path: str | None = None) -> VoiceoverResult:
    source = Path(input_path).expanduser().resolve()
    target = Path(output_path).expanduser().resolve()
    if not source.is_file():
        return VoiceoverResult("blocked", errors=["voice recording is missing"])
    if target.exists():
        return VoiceoverResult("blocked", errors=["Refusing to overwrite existing voiceover"])
    executable = ffmpeg_path or shutil.which("ffmpeg")
    if not executable:
        return VoiceoverResult("blocked", errors=["FFmpeg executable is not installed"])
    try:
        command = build_voiceover_command(str(source), str(target),
                                          target_lufs=target_lufs, true_peak=true_peak)
    except ValueError as exc:
        return VoiceoverResult("needs_revision", errors=[str(exc)])
    command[0] = executable
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = runner(command, check=False, capture_output=True, text=True)
    except OSError as exc:
        return VoiceoverResult("blocked", command, errors=[str(exc)])
    if result.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        return VoiceoverResult("needs_revision", command=command,
                               errors=[(result.stderr or "No normalized voiceover generated")[-4000:]])
    return VoiceoverResult("normalized", str(target), command, [])
