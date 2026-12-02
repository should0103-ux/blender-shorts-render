#!/usr/bin/env python3
"""Assemble original vertical cinematic landscape clips with a generated ambience bed."""
from __future__ import annotations
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

W, H, FPS = 1080, 1920, 30

def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout

def probe(path: Path) -> tuple[float, bool]:
    raw = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-show_entries", "stream=codec_type", "-of", "json", str(path)])
    data = json.loads(raw)
    duration = float(data["format"]["duration"])
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return duration, has_audio

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--style", choices=["mist", "storm", "mixed"], default="mixed")
    ap.add_argument("--output", type=Path, default=Path("final.mp4"))
    ap.add_argument("--transition", type=float, default=0.45)
    ap.add_argument("--wind", type=float, default=0.20, help="Ambience level, 0–1")
    ap.add_argument("clips", nargs="+", type=Path)
    a = ap.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        ap.error("FFmpeg and ffprobe must be installed and available on PATH.")
    if not 0 <= a.wind <= 1:
        ap.error("--wind must be between 0 and 1.")
    if a.transition < 0 or a.transition > 1.5:
        ap.error("--transition must be between 0 and 1.5 seconds.")
    if len(a.clips) > 1 and a.transition == 0:
        ap.error("Use a positive transition duration for multi-shot edits.")

    clips = [p.resolve() for p in a.clips]
    for p in clips:
        if not p.is_file():
            ap.error(f"Missing input clip: {p}")
    info = [probe(p) for p in clips]
    total = sum(d for d, _ in info) - max(0, len(clips)-1) * a.transition
    if total < 15 or total > 30:
        ap.error(f"Estimated finished duration is {total:.2f}s; provide clips that assemble to 15–30s.")

    grade = {
        "mist": "eq=contrast=1.08:saturation=0.92:brightness=-0.015,colorbalance=rs=-0.015:gs=0.012:bs=0.025",
        "storm": "eq=contrast=1.12:saturation=0.98:brightness=-0.02,colorbalance=rs=-0.025:gs=0.018:bs=0.04",
        "mixed": "eq=contrast=1.10:saturation=0.95:brightness=-0.018,colorbalance=rs=-0.02:gs=0.015:bs=0.032",
    }[a.style]

    cmd = ["ffmpeg", "-y"]
    for p in clips:
        cmd += ["-i", str(p)]

    filters = []
    for i in range(len(clips)):
        filters.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps={FPS},setsar=1,{grade},format=yuv420p[v{i}]"
        )

    if len(clips) == 1:
        filters.append("[v0]null[vout]")
    else:
        prev = "v0"
        elapsed = info[0][0]
        for i in range(1, len(clips)):
            out = f"x{i}"
            offset = max(0.0, elapsed - a.transition)
            filters.append(
                f"[{prev}][v{i}]xfade=transition=fade:duration={a.transition}:"
                f"offset={offset:.3f}[{out}]"
            )
            prev = out
            elapsed += info[i][0] - a.transition
        filters.append(f"[{prev}]null[vout]")

    # Original atmospheric ambience generated from filtered noise; no source soundtrack is reused.
    filters.append(
        f"anoisesrc=color=pink:sample_rate=48000:duration={total:.3f}:amplitude=0.30,"
        f"lowpass=f=850,highpass=f=65,volume={a.wind:.3f}[wind]"
    )
    filters.append(
        f"anoisesrc=color=brown:sample_rate=48000:duration={total:.3f}:amplitude=0.20,"
        f"lowpass=f=180,volume={a.wind*0.45:.3f}[rumble]"
    )
    filters.append("[wind][rumble]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.85[aout]")

    cmd += ["-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
            "-t", f"{total:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow",
            "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(a.output.resolve())]
    print(f"Rendering {a.style} look: {len(clips)} shots, approx. {total:.2f}s -> {a.output}")
    subprocess.run(cmd, check=True)
    final_duration, _ = probe(a.output.resolve())
    print(f"Done: {a.output.resolve()} ({final_duration:.2f}s, 1080x1920, 30fps)")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as e:
        print(e.stderr or str(e), file=sys.stderr)
        raise SystemExit(e.returncode or 1)
