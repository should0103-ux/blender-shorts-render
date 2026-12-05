# Live Catalogue Adapters

## Meshy public Community Library
Meshy's official public page advertises 600,000+ free community models. Browsing is public; free-plan downloads are limited and model availability can depend on the model's generation tier. The current Terms describe community-published 3D model outputs as CC0, but this only covers rights the publisher holds and does not clear third-party characters, brands or other material.

- Public catalogue: https://www.meshy.ai/free-3d-models
- Runtime bridge: `meshy_community_provider(query)` is an injected browser/search connector. `normalize_meshy_community_results()` validates Meshy-hosted item URLs and creates review-only candidates.
- The connected Meshy `list_tasks` action lists the user's personal task history, not the public community library. These are separate sources.
- No undocumented Meshy community API or direct-download endpoint is assumed.

## Gobkit public CC0 manifest
- Official free manifest: `GET https://gobkit.com/api/free`, no API key required.
- The adapter searches pack/model metadata and only admits GLB files from the neutral `characters`, `animals`, and `environment` pack kinds.
- The manifest lists model URLs, rig/animation metadata and CC0 terms. Direct files are still candidate-only until human selection and hash/provenance checks.
- Public page and API: https://gobkit.com/freebies and https://gobkit.com/api/free.

## 3D Valley
- 3D Valley advertises a 9,581-model CC0 catalogue and free search/download through its MCP server or REST API.
- API search requires a free account/API credential; the MCP route uses OAuth sign-in. It is a strong next connector candidate, but no authenticated 3D Valley connector is currently available in this runtime.
- Docs: https://3dvalley.com/docs/api and https://3dvalley.com/mcp-server.

## Other read-only catalogue adapters
- Poly Haven: public model API; no key required. Preserve the required Poly Haven credit when using its live API.
- Sketchfab: public model metadata search; downloads require user authentication and exact-item licence/attribution review.
- GitHub: repository search leads only. A repository licence does not prove that individual model/data files are licensed.
- Pixabay: exact item-page discovery and licence verification remain manual; no unsupported API is claimed.

## Run
`search_gobkit_models(query)`, `search_polyhaven_models(query)`, `search_sketchfab_models(query)`, and `search_github_model_repositories(query)` are read-only metadata functions. Meshy public results are injected through `meshy_community_provider(query)`; personal Meshy tasks are injected separately through `meshy_task_provider()`.

## Curated seed catalogue
- `knowledge/free_asset_seed_catalog.json` contains 16 individually identified candidates: a CC0 nature scene, environment props, rigged animated animal GLBs, and one Sketchfab retail-interior blockout candidate.
- The Gobkit candidates are CC0 according to its public free manifest and include exact direct GLB URLs. The retail interior is CC BY-labelled on its item page, requires authenticated download and attribution review, and is not auto-approved.
- The seed catalogue records that the current runtime could not resolve external DNS; therefore it is a source manifest, not proof that the binary files have been downloaded or imported.

## Rights and intake gates
All catalogue results remain candidates. Exact item-page terms, third-party rights, human selection, provenance manifest, file hash and Blender import smoke test remain mandatory. No archive extraction, arbitrary script execution, paid generation or existing `.blend` mutation occurs during discovery.
