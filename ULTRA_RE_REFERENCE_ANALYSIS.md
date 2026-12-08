# ULTRA-RE Denmark — Reference Analysis v1

## Source facts
- Reference: `Why-Denmark-Grew-SnapYT.App(1).mp4`
- Duration: 35.093 seconds
- Frame size: 360 × 640 (9:16)
- Frame rate: 30000/1001 (~29.97 fps)
- Frames: 1,050
- Audio: retained in source; do not copy protected narration/music verbatim without rights.

## Visual language observed from sampled frames
- Stylized-realistic 3D / game-cinematic presentation, not flat 2D.
- Saturated clear-blue skies, broad daylight, green rolling landscapes, dark-blue sea.
- Human characters are full-body 3D figures with readable silhouettes and period-appropriate clothing.
- Historical maritime setting uses wooden sailing vessels, harbor/shipyard details and water.
- Tree sequence moves from planting/young saplings to mature oak trees and a forest reveal.
- Camera alternates wide establishing views, medium character views, and close tree-trunk/forest views.
- Bright cyan/green graphic highlights mark selected planted-tree positions; large yellow numeric callout for 90,000.
- White bold lower-third captions with dark outline/shadow, centered near the bottom.

## Approximate story beats (sampled every ~2 seconds; verify exact boundaries during full frame pass)
1. Historical conflict aftermath / British departure (opening).
2. Wooden sailing vessels and maritime transition.
3. Denmark's long-term tree-planting decision.
4. Marked planting locations and the 90,000 figure.
5. Time passage: saplings becoming mature oaks.
6. Shipyard / timber context and the passage of generations.
7. Material/technology shift to steel vessels.
8. Final forest reveal with people for scale.

## Production acceptance gates
- A real Blender 3D runtime is now verified in GitHub Actions (Blender 5.2.5).
- Smoke-render artifact was downloaded and inspected. This validates the renderer only; it is not the final visual style.
- The first smoke image is visibly low-poly and must not be accepted as a production asset.
- Next gate: import textured CC0 tree/landscape/ship assets, render one representative oak-forest shot at 9:16, and visually compare it to the corresponding source interval.
- No full-video PASS until a newly rendered 35-second MP4 exists and has independent temporal/frame QA.
- Do not use combat choreography, weapon operation, or tactical detail. Historical context can be conveyed with non-combat harbor, ship-at-sea, and aftermath imagery.
