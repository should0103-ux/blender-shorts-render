# Live Catalogue Adapters

## Meshy public Community Library
Meshy's public catalogue is the primary reusable-model source for this department. Earlier notes incorrectly treated the six records returned by the connected `list_tasks` tool as community-library inventory; they are personal account task records only, not a count of the public catalogue. Its official page currently advertises 600,000+ free community models. Browsing is public; downloads require a Meshy account and are subject to plan-specific monthly limits. The current catalogue terms describe community-published models as CC0, but that only covers rights the publisher holds and does not clear third-party characters, brands or other material. Every selected item still needs exact-page and rights review.

- Public catalogue: https://www.meshy.ai/free-3d-models
- Runtime bridge: `meshy_community_provider(query)` is an injected browser/search connector. `normalize_meshy_community_results()` validates Meshy-hosted item URLs, filters unsuitable categories, and creates review-only candidates.
- The connected Meshy `list_tasks` action is a different source: it lists the user's own model tasks, not the public community catalogue. It is kept separate as `meshy_task_provider`.
- No undocumented Meshy community API or direct-download endpoint is assumed. The normalizer never invents download URLs.

## Other read-only catalogue adapters
- Poly Haven: calls the public `GET https://api.polyhaven.com/assets?type=models` endpoint; no key required. Preserve the required Poly Haven credit when using its live API.
- Sketchfab: searches public model metadata; downloading requires user authentication and explicit selection.
- GitHub: searches repository leads only. A repository licence does not prove that individual model/data files are covered.
- Pixabay: exact item-page discovery and licence verification remain manual; no unsupported 3D API is claimed.

## Run
`search_polyhaven_models(query)`, `search_sketchfab_models(query)`, and `search_github_model_repositories(query)` are read-only metadata functions. Meshy community results are injected through `meshy_community_provider(query)`. The user's personal Meshy task history is a separate optional `meshy_task_provider()`.

## Safety and rights gates
All catalogue results remain candidates. Exact item-page licence evidence, third-party-rights review, human selection, provenance manifest and Blender import smoke test are mandatory. The Meshy free-plan download allowance is not unlimited. No automatic download, archive extraction, script execution, paid generation, or Blender import occurs during discovery.
