#!/usr/bin/env python3
"""Download a small rights-cleared Gobkit sample set and record SHA-256 provenance.

Only exact HTTPS URLs and licence metadata supplied by Gobkit's public manifest
are accepted. This script never downloads archives or executes downloaded content.
"""
from __future__ import annotations
import argparse, hashlib, json, re, urllib.request
from pathlib import Path
from urllib.parse import urlparse

MANIFEST_URL = "https://gobkit.com/api/free"
PREFERRED = ("TreeHigh001", "Corgi", "Cashier")

def fetch_json(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": "Zackdfilms-Asset-Validation/1.0"})
    with urllib.request.urlopen(request, timeout=45) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}: {url}")
        return json.load(response)

def collect_models(payload):
    found = {}
    for pack in payload.get("packs", []):
        pack_license = str(pack.get("license", payload.get("license", "")))
        for model in pack.get("models", []):
            item = dict(model)
            item["pack_id"] = pack.get("id")
            item["pack_name"] = pack.get("name")
            item["license"] = item.get("license") or pack_license
            found.setdefault(item.get("id") or item.get("name"), item)
    return found

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--download-dir", required=True)
    parser.add_argument("--manifest", required=True)
    args = parser.parse_args()
    root = Path(args.download_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    payload = fetch_json(MANIFEST_URL)
    models = collect_models(payload)
    selected = []
    for wanted in PREFERRED:
        match = next((m for m in models.values()
                      if wanted.casefold() in {str(m.get("id","")).casefold(),
                                               str(m.get("name","")).casefold()}), None)
        if not match:
            raise RuntimeError(f"Required representative model missing from live manifest: {wanted}")
        license_text = str(match.get("license", ""))
        if "CC0 1.0" not in license_text and "CC0" not in license_text:
            raise RuntimeError(f"Model does not carry explicit CC0 evidence: {wanted}")
        url = str(match.get("url", ""))
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname != "gobkit.com" or not url.lower().endswith(".glb"):
            raise RuntimeError(f"Rejected non-allowlisted model URL for {wanted}: {url}")
        selected.append(match)
    records = []
    for model in selected:
        name = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(model.get("name") or model.get("id")))
        target = root / (name + ".glb")
        request = urllib.request.Request(model["url"], headers={"User-Agent": "Zackdfilms-Asset-Validation/1.0"})
        with urllib.request.urlopen(request, timeout=90) as response, target.open("wb") as out:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}: {model['url']}")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
        data = target.read_bytes()
        if len(data) < 20 or data[:4] != b"glTF":
            target.unlink(missing_ok=True)
            raise RuntimeError(f"Downloaded file is not a binary glTF 2.0: {model['url']}")
        records.append({
            "asset_id": model.get("id"), "name": model.get("name"),
            "pack_id": model.get("pack_id"), "pack_name": model.get("pack_name"),
            "source": "Gobkit public free manifest", "source_manifest": MANIFEST_URL,
            "source_url": model["url"], "format": "glb",
            "license": model.get("license"), "license_evidence": "exact model/pack entry in live public manifest",
            "rigged": bool(model.get("rigged")), "animations": model.get("animations", []),
            "fps": model.get("fps"), "file_name": target.name,
            "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "download_status": "downloaded_and_glb_header_verified",
            "blender_import_status": "pending"
        })
    output = {
        "schema_version": "1.0", "source_manifest": MANIFEST_URL,
        "manifest_model_count": payload.get("totalFreeModels"),
        "license_scope_note": "CC0 evidence is copied from the exact live model/pack entry; this is not a warranty against third-party trademark or publicity rights.",
        "assets": records
    }
    Path(args.manifest).parent.mkdir(parents=True, exist_ok=True)
    Path(args.manifest).write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps({"downloaded": len(records), "assets": records}, indent=2))

if __name__ == "__main__":
    main()
