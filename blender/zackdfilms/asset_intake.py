"""Fail-closed asset intake: local allowlisted files, hash verification, no downloads/extraction."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import bpy

ALLOWED_EXTENSIONS = {".glb", ".gltf", ".fbx"}

def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def _inside_root(path, root):
    resolved = os.path.realpath(path)
    root_resolved = os.path.realpath(root)
    return os.path.commonpath([resolved, root_resolved]) == root_resolved

def import_verified_asset(entry, approved_root):
    path = os.path.realpath(entry["local_path"])
    if not _inside_root(path, approved_root):
        raise PermissionError("Asset path is outside the approved intake directory")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    ext = Path(path).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported asset extension: {ext}")
    expected = str(entry.get("sha256", "")).lower()
    if len(expected) != 64 or sha256_file(path) != expected:
        raise ValueError("SHA256 is missing or does not match the supplied asset")
    before = set(bpy.data.objects.keys())
    if ext in {".glb", ".gltf"}:
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        bpy.ops.import_scene.fbx(filepath=path)
    created = [obj for obj in bpy.data.objects if obj.name not in before]
    if not created:
        raise RuntimeError("Importer completed but created no objects")
    for obj in created:
        obj["zf_asset_source"] = str(entry.get("source_url", ""))
        obj["zf_asset_license"] = str(entry.get("license", "UNVERIFIED"))
        obj["zf_asset_sha256"] = expected
        obj["zf_asset_id"] = str(entry.get("asset_id", Path(path).stem))
    return {"path": path, "sha256": expected, "objects": [o.name for o in created], "object_count": len(created)}

def validate_manifest(path):
    with open(path, "r", encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, list):
        raise ValueError("Asset manifest root must be a list")
    required = {"asset_id", "local_path", "sha256", "source_url", "license", "license_evidence_url"}
    for index, entry in enumerate(data):
        missing = required - set(entry)
        if missing:
            raise ValueError(f"Manifest entry {index} missing: {sorted(missing)}")
        if entry["license"] in {"", "UNKNOWN", "UNVERIFIED"}:
            raise ValueError(f"Manifest entry {index} has no verified license evidence")
        for field in ("source_url", "license_evidence_url"):
            if not str(entry[field]).startswith("https://"):
                raise ValueError(f"Manifest entry {index} requires HTTPS for {field}")
    return data
