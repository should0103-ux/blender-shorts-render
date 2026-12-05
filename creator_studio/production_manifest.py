"""Deterministic production manifests for incremental Zackdfilms builds.

A shot is reusable only when its complete input signature matches and its
previous output still matches the recorded SHA-256. Missing/corrupt outputs
are rebuilt; unrelated unchanged shots are retained.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

MANIFEST_SCHEMA_VERSION = "1.0"


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def file_sha256(path: str | Path) -> str:
    source = Path(path)
    digest = hashlib.sha256()
    with source.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def create_production_manifest(
    project_id: str,
    config: Mapping[str, Any],
    input_files: Sequence[str | Path],
    shots: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    if not isinstance(project_id, str) or not project_id.strip():
        raise ValueError("project_id must be non-empty")
    inputs = {}
    for item in sorted((Path(p) for p in input_files), key=lambda p: str(p)):
        if not item.is_file():
            raise FileNotFoundError(str(item))
        inputs[str(item)] = file_sha256(item)
    shot_records = []
    seen = set()
    for shot in shots:
        shot_id = shot.get("shot_id")
        if not isinstance(shot_id, str) or not shot_id.strip() or shot_id in seen:
            raise ValueError("every shot requires a unique non-empty shot_id")
        seen.add(shot_id)
        dependencies = shot.get("dependencies", [])
        if not isinstance(dependencies, list) or any(dep not in inputs for dep in dependencies):
            raise ValueError(f"shot {shot_id} dependencies must reference hashed input files")
        shot_config = dict(shot.get("config", {}))
        signature = canonical_hash({
            "schema_version": MANIFEST_SCHEMA_VERSION,
            "project_id": project_id,
            "config": dict(config),
            "shot_id": shot_id,
            "shot_config": shot_config,
            "dependency_hashes": {dep: inputs[dep] for dep in dependencies},
        })
        shot_records.append({
            "shot_id": shot_id,
            "config": shot_config,
            "dependencies": dependencies,
            "input_signature": signature,
            "output_path": shot.get("output_path"),
            "output_sha256": shot.get("output_sha256"),
        })
    return {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "project_id": project_id,
        "config": dict(config),
        "input_files": inputs,
        "shots": shot_records,
        "manifest_hash": canonical_hash({
            "schema_version": MANIFEST_SCHEMA_VERSION,
            "project_id": project_id,
            "config": dict(config),
            "input_files": inputs,
            "shots": [{k: v for k, v in s.items() if k not in {"output_path", "output_sha256"}} for s in shot_records],
        }),
    }


def reusable_shot_ids(manifest: Mapping[str, Any]) -> list[str]:
    reusable = []
    for shot in manifest.get("shots", []):
        output = shot.get("output_path")
        expected = shot.get("output_sha256")
        if not isinstance(output, str) or not output or not isinstance(expected, str) or not expected:
            continue
        path = Path(output)
        if path.is_file() and file_sha256(path) == expected:
            reusable.append(shot["shot_id"])
    return reusable


def shots_requiring_render(previous: Mapping[str, Any] | None, current: Mapping[str, Any]) -> list[str]:
    previous_shots = {
        shot["shot_id"]: shot
        for shot in (previous or {}).get("shots", [])
        if isinstance(shot, dict) and isinstance(shot.get("shot_id"), str)
    }
    reusable = set(reusable_shot_ids(previous or {}))
    return [
        shot["shot_id"] for shot in current.get("shots", [])
        if shot["shot_id"] not in previous_shots
        or previous_shots[shot["shot_id"]].get("input_signature") != shot.get("input_signature")
        or shot["shot_id"] not in reusable
    ]


def write_manifest(manifest: Mapping[str, Any], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(target.suffix + ".tmp")
    temp.write_text(json.dumps(dict(manifest), indent=2, sort_keys=True) + "\\n", encoding="utf-8")
    temp.replace(target)
