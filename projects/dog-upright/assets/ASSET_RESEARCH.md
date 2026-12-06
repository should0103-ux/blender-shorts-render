# Dog That Learned To Walk Upright — Asset Intake

Project target: recreate the supplied 32.1-second reference with photorealistic/high-detail 3D assets. Search for free downloadable models first. Do not build from scratch when a suitable downloadable asset exists. Blender is for import, cleanup, materials, rigging/adaptation, animation and rendering.

## Acceptance gate

A candidate is not a final asset until its downloaded file is present, its exact licence/provenance is recorded, it imports in Blender, and its appearance is inspected in a render. Triangle count alone does not prove photorealism. Reject low-poly/stylized assets for hero or close-up use. Keep source downloads immutable and work on copies.

## Verified Blender intake — 2026-12-06

<badge>7 models downloaded and imported in Blender 5.2.5</badge>

| Role | Imported result | Blender inspection / decision |
|---|---|---|
| Hero dog | [Grab3D High Detail Dog](https://grab3d.com/models/animals/dog/) — 329,190 triangles, 4K PBR, CC0 | Good realistic base candidate; static/unrigged. Rigging and closer coat-match work required. |
| Sedan | [Vinish Executive Sedan](https://vinish.dev/free-3d-models/realistic-cars) — 137,812 triangles, 6 mesh objects, CC BY 4.0 | Good detailed vehicle candidate with separate wheels and interior. Recolor duplicate for red and blue shots; include credit. |
| Woman | [Grab3D Woman in Sweater and Jeans](https://grab3d.com/models/characters/woman-in-sweater/) | Rigged GLB imported, but preview shows severe geometry/deformation issue. Reject this variant; test the static version or find another realistic character. |
| Veterinarian | [Mint Veterinarian Character](https://mint.gg/free-3d-models/veterinarian-character) — 19,382 triangles, CC0 | Imported successfully but too low-detail/static for hyperrealistic hero/close-up use. Rejected as final. |
| Dog anatomy | [Mint Dog Anatomy Model](https://mint.gg/free-3d-models/dog-anatomy-model) — 18,658 triangles, CC0 | Imported successfully; keep only as a provisional educational cutaway, subject to close-up review. |
| Mobility support | [Mint Mobility Walker Frame](https://mint.gg/free-3d-models/mobility-walker-frame) — 18,768 triangles, CC0 | Imported successfully but is a human rollator, not a dog wheelchair. Rejected as final. |
| Clinic room | [Innerscene Complete Exam Room](https://www.innerscene.com/tools/library/3d-parts/complete-exam-room-3-5-x-3-m-with-exam-table-9fd6c56e) — 19,960 triangles, CC0 | Imported successfully but too low-detail for the required hyperrealistic clinic. Rejected as final. |

## Remaining required searches

1. High-detail rigged dog matching the brown/white floppy-eared reference, or a suitable rig workflow for the imported high-detail dog.
2. A high-detail rigged woman with a clean Blender import and realistic face/clothing.
3. A high-detail rigged veterinarian/doctor with a lab coat.
4. Exact dog-specific rear-wheel mobility support / dog wheelchair.
5. A high-detail veterinary clinic interior and close-up anatomy assets.

## Verified outputs

- Blender version: 5.2.5 LTS.
- Imported assets: 7.
- Blender review scene: `Dog_Upright_Asset_Review.blend`.
- Contact sheet: `asset_contact_sheet.png` (rendered from actual Blender imports).
- Full source models, report, provenance and previews are in the GitHub Actions artifact:
  [Dog Upright Blender asset import preview](https://github.com/should0103-ux/blender-shorts-render/actions/runs/47660167559).
- Binary files are in the workflow artifact, not committed directly into Git.
- This is an asset-review scene, not the finished animated film scene.

## Production constraints

- Use Blender, not the 3D Animator tool.
- Do not create an asset from scratch while a suitable free downloadable model exists.
- Preserve original downloads and exact licence/attribution text.
- No candidate is marked final until the quality and shot-fit gates pass.
