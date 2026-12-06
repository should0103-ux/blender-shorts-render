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

## Second-pass woman alternatives queued

The first rigged sweater-woman GLB imported with a severe visual geometry/deformation issue. Rather than accept it, the next Blender run downloads and tests two separate static 4K alternatives:

- [Grab3D Woman Base Mesh](https://grab3d.com/models/characters/woman-base-character/) — 305,702 triangles, 4K PBR, CC0. Static version is queued; the separate rigged version has walk/run clips, but use a clean static import first. Outfit adaptation and a Blender rig will be required if accepted.
- [Grab3D Business Woman](https://grab3d.com/models/characters/business-woman/) — 361,500 triangles, 4K PBR, CC0. Static version is queued as a visual/geometry comparison; the suit may not match the casual woman in the reference.

The next workflow run will import both and render textured previews. Neither is approved until the Blender screenshots are inspected.

## Other research notes

- [CGTrader Realistic Contemporary Woman](https://www.cgtrader.com/free-3d-models/character/woman/realistic-contemporary-woman-3d-model-rigged-game-ready-female-character-fc1) advertises a full rig, 4K PBR maps and 775,570 polygons. It is marked free with a Royalty-Free licence (commercial project use allowed; raw-file redistribution prohibited), but download access and import have not been verified. Keep as a lead only, not a downloaded asset.
- [3DAssets.dev Veterinary Clinic pack](https://3dassets.dev/demos/clinic-and-veterinary-practice) is CC0 and includes 121 models / 19.1 MB, but the pack is web-optimised and many props are only around 1–6k triangles. It may help as background blockout/props, but it does not meet the hero hyperrealism bar and is not approved as a final clinic environment.
- [Vet Atlas](https://github.com/Ketbome/vet-atlas) provides dog anatomy layers and roughly 100 dog structures under a project with MIT code and CC BY-SA 4.0 content. It is an anatomy reference lead; individual model export format and content reuse compatibility need separate licence and file verification before use.
