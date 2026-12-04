# Production Asset Sourcing & Intake v1

## Purpose
Add five specialists to Department 3: discovery, rights review, technical inspection, visual matching and safe intake. Reuse suitable models rather than rebuilding every object.

## Candidate sources
- Pixabay 3D Models: https://pixabay.com/3d-models/ — verify exact item page and Pixabay License. Pixabay FAQ includes 3D models and describes commercial use; terms prohibit standalone redistribution of downloaded content.
- Poly Haven: https://polyhaven.com/models/ — CC0 model library; preserve provenance anyway.
- Sketchfab: https://sketchfab.com/ — licence is model-specific.
- GitHub: https://github.com/ — discovery source only; model/data files need an explicit applicable licence. Repository code licence is not enough.
- Kenney: https://kenney.nl/assets/ and Quaternius: https://quaternius.com/ — verify exact pack terms.
- Poly Pizza: https://poly.pizza/ — verify per-model licence and attribution.
- Meshy: reuse existing user-owned assets first. New generation may consume credits; propose and wait for explicit approval.

## Sequence
Asset Scout -> Asset License Reviewer -> Model Technical Inspector -> Visual Asset Matcher -> Asset Intake Curator.

## Runtime
creator_studio.asset_sourcing.run_asset_sourcing_department(approved_blueprint, agent_call, candidate_provider=None, commercial_use=True). Discovery and agent adapters are injected. Read-only Poly Haven, GitHub repository-search and Sketchfab metadata adapters are wired. Meshy's 600,000+ public community library is supported through an injected browser/search provider and a validated candidate normalizer; the connected list_tasks action is only for the user's personal task history. No automatic file download, archive extraction, Blender import or new Meshy generation is wired yet. Meshy community search requires an actual browser/search provider to be injected; no undocumented Meshy catalogue API is assumed. The pipeline ranks candidates only after rights review. Human selection and Blender import smoke test remain mandatory.

## Rights gates
Unknown evidence means human review. NC is blocked for monetized video. ND is conservatively blocked when adaptation rights are unclear. CC BY needs attribution. Pixabay raw files cannot be redistributed standalone. GitHub code licences do not automatically cover model files. Check trademarks, logos and third-party rights separately.

## Intake and preservation
The manifest records source, author, licence, attribution, date, file size, format and SHA-256. Keep original files immutable; normalize in a new versioned workspace. Allowlist model formats, reject scripts/path traversal, and never run scripts inside downloads. Do not overwrite existing .blend files.

## Status boundaries
A candidate is not an ingested asset. Ingestion requires verified download, manifest, licence gate and successful Blender import smoke test. This is structured agent knowledge and orchestration, not model-weight fine-tuning.
