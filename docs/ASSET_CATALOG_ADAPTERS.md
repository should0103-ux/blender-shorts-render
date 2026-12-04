# Live Catalogue Adapters

## Implemented read-only adapters
- Poly Haven: calls the public `GET https://api.polyhaven.com/assets?type=models` endpoint, filters model metadata and returns the per-asset files endpoint. No API key is required. Poly Haven assets are CC0; using the live API in the Zackdfilms tooling must include a visible Powered by Poly Haven credit. A human must still choose the file variant and approve download/import.
- Sketchfab: uses the public model metadata search endpoint. Download is not attempted; Sketchfab requires user authentication and an explicit download request.\n- GitHub: uses REST repository search. It returns repository leads only. A repository's declared licence is not proof that individual model/data files are covered; every model file needs its own provenance/licence check. Search API rate limits apply.
- Sketchfab: searches public model metadata. Download requests are intentionally not implemented in this adapter because Sketchfab requires user authentication and an explicit download request. A user OAuth flow is required before downloads.

## Deliberately not represented as API integrations
- Pixabay: its 3D model catalogue can be searched through the public website, but this module does not claim an undocumented 3D catalogue API. Search results must be opened and item terms checked manually.
- Meshy: existing user-owned assets can be connected through an authenticated account workflow. New generation is not triggered by discovery and must have explicit credit approval.

## Run
`search_polyhaven_models(query)`, `search_github_model_repositories(query)`, and `search_sketchfab_models(query)` are read-only metadata functions. They return candidate leads, not production-cleared downloads. Network access is required at runtime; tests inject a fake JSON transport.

## Safety gates
No automatic download, archive extraction, script execution, paid generation, or Blender import occurs in catalogue search. Exact asset-page licence evidence and human approval remain mandatory.


## Existing Meshy library integration
The runtime accepts an optional `meshy_task_provider` callback. It normalizes only succeeded model tasks into candidate records. It does not start generation, download a model, or treat the task as rights-cleared. The connected Meshy list-tasks action returned six succeeded model tasks during the current integration check; each remains subject to account ownership, applicable terms, selection and download approval.
