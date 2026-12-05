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
- Gobkit: https://gobkit.com/api/free — read-only public manifest; exact per-model and pack entries expose GLB URLs, rig/animation metadata and CC0 evidence. Current live manifest advertises 453 free models (dynamic count, not a permanent guarantee).

## Sequence
Asset Scout -> Asset License Reviewer -> Model Technical Inspector -> Visual Asset Matcher -> Asset Intake Curator.

## Runtime
creator_studio.asset_sourcing.run_asset_sourcing_department(approved_blueprint, agent_call, candidate_provider=None, commercial_use=True). Discovery and agent adapters are injected. Read-only Poly Haven, GitHub repository-search, Sketchfab metadata and Gobkit manifest adapters are wired. Meshy's public community catalogue remains supported through an injected browser/search provider; the connected list_tasks action is only the user's personal task history. No Meshy generation is started by discovery.

## Automated asset-import validation gate
The blender-import-validation GitHub Actions job exercises a real external download and Blender import path:
1. tools/validate_asset_imports.py reads the live Gobkit manifest, chooses representative environment, animal and human-character models by exact metadata IDs/names, requires explicit CC0 evidence from each model/pack entry, restricts downloads to HTTPS gobkit.com .glb URLs, verifies the binary glTF header, and records source URL, licence evidence, byte size and SHA-256.
2. tools/blender_asset_smoke_test.py imports each downloaded GLB into a clean Blender scene, verifies mesh objects, records armatures/actions, and renders a small PNG smoke frame.
3. CI uploads the downloaded test assets, provenance JSON, Blender report and smoke renders as the department-3a-asset-import-validation artifact.

Run it from GitHub Actions by opening the Asset sourcing tests workflow and choosing Run workflow, or inspect the automatically triggered run for the branch/PR. The job is fail-closed: unavailable URLs, missing CC0 evidence, invalid GLB data, missing mesh imports or failed renders fail the gate. Test assets are kept as workflow artifacts for 30 days and are not committed into the repository. Existing .blend files are never opened for writing or overwritten.

## Rights gates
Unknown evidence means human review. NC is blocked for monetized video. ND is conservatively blocked when adaptation rights are unclear. CC BY needs attribution. Pixabay raw files cannot be redistributed standalone. GitHub code licences do not automatically cover model files. Check trademarks, logos and third-party rights separately. CC0 only covers rights held by the publisher; it does not clear third-party marks or publicity rights.

## Intake and preservation
The manifest records source, author/pack, licence, attribution/evidence, date/source URL, file size, format and SHA-256. Keep original files immutable; normalize in a new versioned workspace. Allowlist model formats, reject scripts/path traversal, and never run scripts inside downloads. Do not overwrite existing .blend files.

## Status boundaries
The validation harness is committed but is not itself a passing validation result. Department 3A remains blocked until the latest branch CI run reports blender-import-validation green and its artifact contains the three model binaries, SHA-256 provenance, Blender import report and smoke-render PNGs. This is structured agent knowledge and orchestration, not model-weight fine-tuning.
