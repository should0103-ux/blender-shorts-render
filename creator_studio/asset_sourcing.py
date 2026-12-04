"""Provider-neutral 3D asset sourcing, rights gating and intake manifests."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from .catalog_adapters import search_polyhaven_models, search_github_model_repositories, search_sketchfab_models, search_gobkit_models, normalize_meshy_tasks, normalize_meshy_community_results

AGENTS = ("asset_scout", "asset_license_reviewer", "model_technical_inspector", "visual_asset_matcher", "asset_intake_curator")
ALLOWED_FORMATS = {".blend", ".glb", ".gltf", ".fbx", ".obj", ".usd", ".usdz"}
NONCOMMERCIAL_LICENSE_MARKERS = ("BY-NC", "NONCOMMERCIAL")
NO_DERIVATIVES_LICENSE_MARKERS = ("BY-ND",)
SAFE_DECISIONS = {"approved", "approved_with_attribution"}

@dataclass
class AssetSourcingResult:
    status: str
    candidates: list[dict[str, Any]] = field(default_factory=list)
    selected: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    handoff: dict[str, Any] = field(default_factory=dict)

def _load_instruction(name: str) -> str:
    root = Path(__file__).resolve().parent.parent
    prompt = (root / "agents" / (name + ".md")).read_text(encoding="utf-8")
    guide = root / "knowledge" / "multi_video_production_intelligence_2026-12-04.md"
    if guide.is_file():
        prompt += "\n\n" + guide.read_text(encoding="utf-8")
    deep = root / "knowledge" / "eight_video_deep_audit_addendum_2026-12-04.md"
    if deep.is_file():
        prompt += "\n\n" + deep.read_text(encoding="utf-8")
    return prompt

def _parse(raw: str, agent: str) -> dict[str, Any]:
    try: value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc: raise ValueError(f"{agent} returned invalid JSON: {exc}") from exc
    if not isinstance(value, dict): raise ValueError(f"{agent} output must be a JSON object")
    return value

def assess_candidate(candidate: Mapping[str, Any], commercial_use: bool = True) -> list[str]:
    issues = []
    for key in ("candidate_id", "asset_id", "source_name", "asset_page_url", "license_id", "license_url"):
        if not candidate.get(key): issues.append("missing " + key)
    if candidate.get("license_verified") is not True: issues.append("licence evidence is not verified")
    license_id = str(candidate.get("license_id") or "").upper().replace("_", "-")
    normalized_license = license_id.replace(" ", "").replace("/", "-")
    if commercial_use and any(marker in normalized_license for marker in NONCOMMERCIAL_LICENSE_MARKERS):
        issues.append("licence is incompatible with monetized/commercial production")
    if any(marker in normalized_license for marker in NO_DERIVATIVES_LICENSE_MARKERS) and candidate.get("adaptation_required", True):
        issues.append("NoDerivatives licence requires human review when model adaptation is planned")
    if not candidate.get("download_url"): issues.append("download URL is not verified")
    fmt = str(candidate.get("format") or "").lower().lstrip(".")
    if fmt and ("." + fmt) not in ALLOWED_FORMATS: issues.append("unsupported model format: " + fmt)
    if candidate.get("rights_decision") not in SAFE_DECISIONS: issues.append("rights decision is not approved")
    if candidate.get("rights_decision") == "approved_with_attribution" and not candidate.get("attribution_text"):
        issues.append("attribution text is required but missing")
    return issues

def score_candidate(candidate: Mapping[str, Any]) -> float:
    weights = (("visual_match", .40), ("shot_utility", .25), ("technical_readiness", .20), ("rights_confidence", .15))
    return round(sum(max(0.0, min(1.0, float(candidate.get(k, 0)))) * w
                     for k, w in weights if isinstance(candidate.get(k), (int, float))), 4)

def build_asset_manifest(candidate: Mapping[str, Any], source_file: str | Path, checked_on: str | None = None) -> dict[str, Any]:
    path = Path(source_file)
    if not path.is_file(): raise FileNotFoundError(path)
    suffix = path.suffix.lower()
    if suffix not in ALLOWED_FORMATS: raise ValueError("unsupported asset format: " + suffix)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"asset_id": candidate["asset_id"], "candidate_id": candidate["candidate_id"],
            "source_name": candidate["source_name"], "asset_page_url": candidate["asset_page_url"],
            "author": candidate.get("author"), "license_id": candidate["license_id"],
            "license_url": candidate["license_url"], "license_verified": candidate.get("license_verified") is True,
            "attribution_text": candidate.get("attribution_text"), "checked_on": checked_on or date.today().isoformat(),
            "source_filename": path.name, "format": suffix[1:], "file_size_bytes": path.stat().st_size,
            "sha256": digest, "status": "source_file_verified_pending_blender_import", "blender_import_tested": False}

def default_catalogue_provider(approved_blueprint: Mapping[str, Any],
    meshy_community_provider: Callable[[str], Sequence[Mapping[str, Any]]] | None = None) -> list[dict[str, Any]]:
    """Search public catalogues; Meshy community results use an injected browser/search connector."""
    inventory = approved_blueprint.get("asset_inventory", [])
    candidates: list[dict[str, Any]] = []
    warnings: list[str] = []
    queries = []
    for item in inventory:
        if isinstance(item, dict):
            query = item.get("name") or item.get("asset_name") or item.get("description") or item.get("asset_type")
        else:
            query = str(item)
        if isinstance(query, str) and query.strip() and query.strip() not in queries:
            queries.append(query.strip())
    if queries:
        try:
            candidates.extend(search_gobkit_models(" ".join(queries), limit=100))
        except Exception as exc:
            warnings.append(f"Gobkit search failed: {exc}")
    for query in queries[:8]:
        if meshy_community_provider is not None:
            try:
                raw_meshy = meshy_community_provider(query)
                candidates.extend(normalize_meshy_community_results([dict(x, catalogue_query=query) for x in raw_meshy]))
            except Exception as exc:
                warnings.append(f"Meshy community search failed for {query!r}: {exc}")
        for source, searcher in (("Poly Haven", search_polyhaven_models),
                                 ("Sketchfab", search_sketchfab_models),
                                 ("GitHub", search_github_model_repositories)):
            try:
                candidates.extend(searcher(query, limit=10))
            except Exception as exc:
                warnings.append(f"{source} search failed for {query!r}: {exc}")
    if warnings:
        for candidate in candidates:
            candidate["catalogue_warnings"] = warnings
    if not candidates and warnings:
        raise RuntimeError("All configured catalogue searches failed: " + "; ".join(warnings))
    # Stable de-duplication across repeated inventory terms.
    unique = {}
    for candidate in candidates:
        unique.setdefault(candidate.get("candidate_id"), candidate)
    return list(unique.values())


def run_asset_sourcing_department(approved_blueprint: Mapping[str, Any],
    agent_call: Callable[[str, str, dict[str, Any]], str],
    candidate_provider: Callable[[Mapping[str, Any]], Sequence[Mapping[str, Any]]] | None = None,
    commercial_use: bool = True,
    meshy_task_provider: Callable[[], Sequence[Mapping[str, Any]]] | None = None,
    meshy_community_provider: Callable[[str], Sequence[Mapping[str, Any]]] | None = None) -> AssetSourcingResult:
    if approved_blueprint.get("approval_status") != "approved":
        return AssetSourcingResult(status="blocked", errors=["Approved production blueprint is required"])
    if not approved_blueprint.get("asset_inventory"):
        return AssetSourcingResult(status="blocked", errors=["Blueprint asset_inventory is required"])
    provider = candidate_provider or (lambda blueprint: default_catalogue_provider(blueprint, meshy_community_provider))
    try:
        discovered = [dict(x) for x in provider(approved_blueprint)]
        if meshy_task_provider is not None:
            discovered.extend(normalize_meshy_tasks([dict(x) for x in meshy_task_provider()]))
    except Exception as exc:
        return AssetSourcingResult(status="needs_revision", errors=[f"catalogue provider failed: {exc}"])
    shared = {"approved_blueprint": dict(approved_blueprint), "candidate_records": discovered,
      "commercial_or_monetized_video": commercial_use, "no_download_or_paid_generation": True,
      "source_policy": {"Pixabay":"verify exact item page and Pixabay License; no standalone raw-file redistribution",
       "GitHub":"model files need explicit applicable licence; code licence alone is insufficient",
       "Sketchfab":"verify exact downloadable model licence", "Poly Haven/Kenney/Quaternius":"verify exact asset or pack terms", "Gobkit":"official free manifest marks selected packs CC0; verify exact file and provenance",
       "Meshy":"public community-library results may be injected through meshy_community_provider; list_tasks is only the user personal task library via meshy_task_provider; no generation or credit spend during discovery"}}
    outputs = {}
    for name in AGENTS:
        try: outputs[name] = _parse(agent_call(name, _load_instruction(name), {**shared, "previous_outputs": outputs}), name)
        except Exception as exc: return AssetSourcingResult(status="needs_revision", errors=[str(exc)])
        if outputs[name].get("blockers"):
            return AssetSourcingResult(status="blocked", candidates=discovered, errors=[name + " reported blockers"])
    if not discovered:
        discovered = [dict(x) for x in outputs.get("asset_scout", {}).get("candidates", []) if isinstance(x, dict)]
    def rows_by_candidate(agent: str, key: str) -> dict[str, dict[str, Any]]:
        rows = outputs.get(agent, {}).get(key, [])
        if not isinstance(rows, list):
            return {}
        return {row["candidate_id"]: row for row in rows
                if isinstance(row, dict) and isinstance(row.get("candidate_id"), str)}
    evidence_sets = (
        rows_by_candidate("asset_license_reviewer", "reviews"),
        rows_by_candidate("model_technical_inspector", "inspections"),
        rows_by_candidate("visual_asset_matcher", "matches"),
        rows_by_candidate("asset_intake_curator", "intake_plan"),
    )
    ranked = []
    for raw in discovered:
        item = dict(raw)
        for evidence in evidence_sets:
            row = evidence.get(item.get("candidate_id"), {})
            item.update({k: v for k, v in row.items() if k != "candidate_id"})
        item["score"] = score_candidate(item)
        item["gate_issues"] = assess_candidate(item, commercial_use)
        item["eligible"] = not item["gate_issues"]
        ranked.append(item)
    ranked.sort(key=lambda x: (x["eligible"], x["score"]), reverse=True)
    limit = approved_blueprint.get("asset_candidate_limit", 10)
    if not isinstance(limit, int) or limit < 1:
        return AssetSourcingResult(status="blocked", candidates=ranked, errors=["asset_candidate_limit must be a positive integer"])
    selected = [x for x in ranked if x["eligible"]][:limit]
    status = "ready_for_human_approval" if selected else ("needs_rights_or_source_review" if ranked else "no_candidates_found")
    handoff = {"department":"production_asset_sourcing_v1","status":status,"selected_candidates":selected,
      "unresolved_candidates":[x for x in ranked if not x["eligible"]], "requires_human_selection_before_download":True, "catalogue_search_performed":True,
      "requires_import_smoke_test_before_ingestion":True, "paid_generation_performed":False,
      "existing_blend_files_mutated":False}
    return AssetSourcingResult(status=status, candidates=ranked, selected=selected, handoff=handoff)
