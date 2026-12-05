"""SRT caption authoring and timing validation for approved narration cues."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class CaptionResult:
    status: str
    output_path: str | None = None
    errors: list[str] | None = None


def validate_caption_cues(cues: list[dict[str, Any]]) -> list[str]:
    if not isinstance(cues, list) or not cues:
        return ["caption cues must be a non-empty list"]
    errors: list[str] = []
    previous_end = 0.0
    for index, cue in enumerate(cues):
        start, end, text = cue.get("start_seconds"), cue.get("end_seconds"), cue.get("text")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)) or start < 0 or end <= start:
            errors.append(f"cue {index + 1} has invalid timing")
            continue
        if start < previous_end:
            errors.append(f"cue {index + 1} overlaps the previous cue")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"cue {index + 1} has empty text")
        if isinstance(text, str) and len(text) > 84:
            errors.append(f"cue {index + 1} exceeds 84 characters; split it")
        previous_end = end
    return errors


def _stamp(seconds: float) -> str:
    millis = round(seconds * 1000)
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def render_srt(cues: list[dict[str, Any]]) -> str:
    errors = validate_caption_cues(cues)
    if errors:
        raise ValueError("; ".join(errors))
    blocks = []
    for index, cue in enumerate(cues, 1):
        blocks.append(f"{index}\n{_stamp(float(cue['start_seconds']))} --> "
                      f"{_stamp(float(cue['end_seconds']))}\n{cue['text'].strip()}")
    return "\n\n".join(blocks) + "\n"


def write_srt(cues: list[dict[str, Any]], output_path: str) -> CaptionResult:
    try:
        content = render_srt(cues)
    except ValueError as exc:
        return CaptionResult("needs_revision", errors=[str(exc)])
    target = Path(output_path).expanduser().resolve()
    if target.exists():
        return CaptionResult("blocked", errors=["Refusing to overwrite existing captions"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return CaptionResult("written", str(target), [])
