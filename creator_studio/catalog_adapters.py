"""Read-only catalogue adapters. Search metadata only; never download or execute assets."""
from __future__ import annotations
import json
import os
import urllib.parse
import urllib.request
from urllib.parse import urlparse
from typing import Any, Callable

JsonFetcher = Callable[[str, dict[str, str]], Any]

def _fetch_json(url: str, headers: dict[str, str] | None = None) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent":"ZackdfilmsAssetScout/1.0", **(headers or {})})
    with urllib.request.urlopen(request, timeout=20) as response:
        if response.status != 200:
            raise RuntimeError(f"catalogue returned HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))

def _tokens(query: str) -> set[str]:
    return {part.lower() for part in query.replace("-", " ").replace("_", " ").split() if len(part) > 1}

def search_polyhaven_models(query: str, fetch_json: JsonFetcher = _fetch_json, limit: int = 30) -> list[dict[str, Any]]:
    """Search Poly Haven's public CC0 model catalogue; no key required."""
    if limit < 1 or limit > 100:
        raise ValueError("limit must be between 1 and 100")
    url = "https://api.polyhaven.com/assets?type=models"
    data = fetch_json(url, {})
    terms = _tokens(query)
    results = []
    for asset_id, row in data.items():
        haystack = " ".join([str(row.get("name", "")), str(row.get("description", "")),
            str(row.get("category", "")), " ".join(row.get("tags", []))]).lower()
        if terms and not all(term in haystack for term in terms):
            continue
        results.append({
            "candidate_id": f"polyhaven:{asset_id}", "asset_id": f"polyhaven_{asset_id}",
            "source_name": "Poly Haven", "source_type": "Poly Haven",
            "asset_page_url": f"https://polyhaven.com/a/{urllib.parse.quote(asset_id)}",
            "download_url": None, "download_options_endpoint": f"https://api.polyhaven.com/files/{urllib.parse.quote(asset_id)}",
            "author": ", ".join(row.get("authors", {}).keys()) or None,
            "license_id": "CC0-1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "license_verified": True, "attribution_text": None, "format": None,
            "dimensions_m": None, "polycount": row.get("polycount"), "rigged": None, "animated": None,
            "texture_maps": [], "thumbnail_url": row.get("thumbnail_url"),
            "description": row.get("description"), "source_metadata": row,
            "rights_decision": "needs_human_review"
        })
    results.sort(key=lambda item: (item.get("polycount") is not None, item.get("download_count", 0)), reverse=True)
    return results[:limit]

def get_polyhaven_download_options(asset_id: str, fetch_json: JsonFetcher = _fetch_json) -> dict[str, Any]:
    if not asset_id or "/" in asset_id or ".." in asset_id:
        raise ValueError("invalid Poly Haven asset ID")
    return fetch_json(f"https://api.polyhaven.com/files/{urllib.parse.quote(asset_id)}", {})

def search_github_model_repositories(query: str, fetch_json: JsonFetcher = _fetch_json,
                                     token: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    """Find repository leads only. Never treat repository code licence as model-file permission."""
    if not query.strip():
        raise ValueError("query is required")
    params = urllib.parse.urlencode({"q": query + " 3d model", "per_page": min(max(limit, 1), 30)})
    headers = {"Accept":"application/vnd.github+json", "X-GitHub-Api-Version":"2022-11-28"}
    token = token or os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    payload = fetch_json("https://api.github.com/search/repositories?" + params, headers)
    results = []
    for repo in payload.get("items", []):
        full_name = repo.get("full_name")
        if not full_name:
            continue
        results.append({
            "candidate_id": f"github-repo:{full_name}", "asset_id": f"github_{full_name.replace('/', '_')}",
            "source_name": "GitHub repository lead", "source_type": "GitHub",
            "asset_page_url": repo.get("html_url"), "download_url": None, "author": (repo.get("owner") or {}).get("login"),
            "license_id": ((repo.get("license") or {}).get("spdx_id")) or None,
            "license_url": ((repo.get("license") or {}).get("url")) or None,
            "license_verified": False, "attribution_text": None, "format": None,
            "description": repo.get("description"), "stars": repo.get("stargazers_count"),
            "rights_decision": "needs_human_review",
            "rights_notes": "Repository metadata is a discovery lead only; verify licence coverage of exact model files."
        })
    return results

def search_sketchfab_models(query: str, fetch_json: JsonFetcher = _fetch_json, limit: int = 20) -> list[dict[str, Any]]:
    """Search public Sketchfab model metadata; downloading requires user OAuth."""
    if not query.strip():
        raise ValueError("query is required")
    params = urllib.parse.urlencode({"type":"models", "q":query, "downloadable":"true", "count":min(max(limit,1),30)})
    payload = fetch_json("https://api.sketchfab.com/v3/search?" + params, {})
    results = []
    for model in payload.get("results", []):
        uid = model.get("uid")
        if not uid:
            continue
        license_info = model.get("license") or {}
        results.append({
            "candidate_id": f"sketchfab:{uid}", "asset_id": f"sketchfab_{uid}",
            "source_name": "Sketchfab", "source_type": "Sketchfab",
            "asset_page_url": model.get("viewerUrl") or f"https://sketchfab.com/3d-models/{uid}",
            "download_url": None, "author": (model.get("user") or {}).get("displayName"),
            "license_id": license_info.get("label"), "license_url": license_info.get("url"),
            "license_verified": False, "attribution_text": None, "format": None,
            "thumbnail_url": ((model.get("thumbnails") or {}).get("images") or [{}])[0].get("url"),
            "description": model.get("description"), "downloadable": model.get("isDownloadable", False),
            "rights_decision": "needs_human_review",
            "rights_notes": "Confirm exact model licence and authenticate the user before requesting its download."
        })
    return results

def normalize_meshy_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Turn existing succeeded Meshy tasks into review-only candidates; never starts generation."""
    results = []
    for task in tasks:
        if task.get("status") != "SUCCEEDED" or task.get("task_type") not in (None, "model"):
            continue
        task_id = task.get("task_id")
        if not task_id:
            continue
        results.append({
            "candidate_id": f"meshy:{task_id}", "asset_id": f"meshy_{task_id}",
            "source_name": "Existing Meshy library model", "source_type": "Meshy",
            "asset_page_url": None, "download_url": None, "author": None,
            "license_id": None, "license_url": None, "license_verified": False,
            "attribution_text": None, "format": None, "dimensions_m": None,
            "polycount": None, "rigged": None, "animated": None, "texture_maps": [],
            "thumbnail_url": task.get("thumbnail_url"), "preview_model_url": task.get("preview_model_url"),
            "available_formats": task.get("formats", []), "task_id": task_id,
            "task_prompt": task.get("prompt"), "textured": task.get("textured"),
            "rights_decision": "needs_human_review",
            "rights_notes": "Existing Meshy task found. Confirm account ownership and applicable Meshy terms; download only after human selection."
        })
    return results


MESHY_COMMUNITY_LIBRARY_URL = "https://www.meshy.ai/free-3d-models"
# Keep catalogue intake focused on neutral storytelling assets.
_BLOCKED_CONTENT_MARKERS = ("weapon", "firearm", "gun", "knife", "ammunition", "explosive", "drug", "tobacco", "alcohol", "gambling")

def normalize_meshy_community_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalize results obtained by a permitted browser/search connector from Meshy's public community library.

    Meshy's public catalogue is a website, not the user's personal list_tasks endpoint.
    This function intentionally does not invent a private API or download URL.
    """
    if not isinstance(results, list):
        return []
    normalized = []
    for row in results:
        if not isinstance(row, dict):
            continue
        title = str(row.get("title") or row.get("name") or "").strip()
        page_url = row.get("asset_page_url") or row.get("url")
        if not title or not isinstance(page_url, str):
            continue
        parsed = urlparse(page_url)
        if parsed.scheme != "https" or parsed.hostname not in {"meshy.ai", "www.meshy.ai"}:
            continue
        safety_text = " ".join(str(row.get(key) or "") for key in ("title", "name", "category", "tags", "description")).lower()
        if any(marker in safety_text for marker in _BLOCKED_CONTENT_MARKERS):
            continue
        stable_id = str(row.get("model_id") or row.get("id") or parsed.path.rstrip("/").split("/")[-1]).strip()
        if not stable_id:
            continue
        normalized.append({
            "candidate_id": f"meshy-community:{stable_id}",
            "asset_id": f"meshy_community_{stable_id}",
            "source_name": "Meshy Community Library",
            "source_type": "Meshy Community Library",
            "asset_page_url": page_url,
            "download_url": None,
            "author": row.get("author") or row.get("creator"),
            "license_id": row.get("license_id") or "CC0",
            "license_url": row.get("license_url") or "https://creativecommons.org/publicdomain/zero/1.0/",
            "license_verified": False,
            "attribution_text": row.get("attribution_text"),
            "format": row.get("format"),
            "dimensions_m": row.get("dimensions_m"),
            "polycount": row.get("polycount"),
            "rigged": row.get("rigged"),
            "animated": row.get("animated"),
            "texture_maps": row.get("texture_maps") or [],
            "thumbnail_url": row.get("thumbnail_url"),
            "description": row.get("description"),
            "catalogue_query": row.get("catalogue_query"),
            "rights_decision": "needs_human_review",
            "rights_notes": "Meshy community library listing. Confirm the exact item page, current community terms, third-party rights and account download eligibility before intake."
        })
    return normalized


GOBKIT_FREE_API = "https://gobkit.com/api/free"
GOBKIT_ALLOWED_KINDS = {"characters", "animals", "environment"}

def search_gobkit_models(query: str, fetch_json: JsonFetcher = _fetch_json, limit: int = 50) -> list[dict[str, Any]]:
    """Search Gobkit's public no-auth CC0 manifest for GLB models in neutral asset packs."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query is required")
    if limit < 1 or limit > 200:
        raise ValueError("limit must be between 1 and 200")
    payload = fetch_json(GOBKIT_FREE_API, {})
    packs = payload.get("packs", []) if isinstance(payload, dict) else []
    terms = _tokens(query)
    results = []
    for pack in packs:
        if not isinstance(pack, dict) or pack.get("kind") not in GOBKIT_ALLOWED_KINDS:
            continue
        pack_license = str(pack.get("license") or payload.get("license") or "")
        if "CC0" not in pack_license.upper():
            continue
        pack_name = str(pack.get("name") or "")
        for model in pack.get("models", []):
            if not isinstance(model, dict) or str(model.get("format") or "").lower() != "glb":
                continue
            name = str(model.get("name") or "").strip()
            url = model.get("url")
            parsed = urlparse(url) if isinstance(url, str) else None
            if not name or parsed is None or parsed.scheme != "https" or parsed.hostname != "gobkit.com" or not parsed.path.lower().endswith(".glb"):
                continue
            model_license = str(model.get("license") or pack_license)
            if "CC0" not in model_license.upper():
                continue
            haystack = (pack_name + " " + name + " " + str(model.get("description") or "")).lower()
            if terms and not any(term in haystack for term in terms):
                continue
            model_id = str(model.get("id") or name.lower().replace(" ", "-"))
            animations = model.get("animations") or pack.get("animations") or []
            results.append({
                "candidate_id": f"gobkit:{pack.get('id', 'pack')}:{model_id}",
                "asset_id": f"gobkit_{pack.get('id', 'pack')}_{model_id}".replace(" ", "_"),
                "source_name": "Gobkit",
                "source_type": "Gobkit CC0 Library",
                "asset_page_url": "https://gobkit.com/freebies",
                "download_url": url,
                "author": pack.get("author"),
                "license_id": "CC0-1.0",
                "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                "license_verified": True,
                "attribution_text": None,
                "format": "glb",
                "rigged": bool(model.get("rigged", pack.get("rigged", False))),
                "animated": bool(animations),
                "fps": model.get("fps", pack.get("fps")),
                "animations": animations,
                "thumbnail_url": model.get("thumbnail_url"),
                "description": f"{pack_name}: {name}",
                "rights_decision": "needs_human_review",
                "rights_notes": "Official Gobkit free manifest marks this pack CC0; retain exact source URL and verify the downloaded file hash before use.",
                "source_metadata": {"pack_id": pack.get("id"), "pack_name": pack_name, "model_id": model_id}
            })
    results.sort(key=lambda row: (row.get("rigged", False), row.get("animated", False)), reverse=True)
    return results[:limit]
