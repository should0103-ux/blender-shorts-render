# blender-shorts-render
Procedural Blender 5.2 short ("The Phone That Never Stopped Ringing"), 9:16, 36 s @ 30 fps.
`scripts/build_scene.py` builds the house/dog/phone, `scripts/shots.py` keys 12 shots, `.github/workflows/render.yml` renders 1080 frames in 20 parallel chunks.

## Open the actual Blender desktop in your browser

**Launch this repository's Codespace:**  
https://github.com/codespaces/new?repo=should0103-ux/blender-shorts-render&ref=feat/blender-browser-desktop

1. Sign in to GitHub and open the launch link above.
2. Choose **Create codespace** for branch `feat/blender-browser-desktop`.
3. Wait for the first setup to finish. It installs Blender and the browser desktop.
4. In the Codespace, open the **Ports** tab and open port **6080** (label: Blender Desktop). Keep it **Private**.
5. In the noVNC page, press **Connect**. Blender opens in the remote desktop.

This is the real Blender GUI streamed to a browser, not a Three.js clone. On Android, use Chrome and rotate to landscape; a Bluetooth mouse/keyboard can make desktop controls easier.

## Limits

- This is a Codespaces launcher, not a permanent public website. The Codespace must be running for Blender to be available.
- GitHub Codespaces has a maximum 12-hour lifetime per session and may stop earlier after inactivity. Free monthly compute/storage quotas apply. See https://docs.github.com/en/codespaces/about-codespaces/understanding-the-codespace-lifecycle and https://docs.github.com/en/billing/concepts/product-billing/github-codespaces.
- Browser streaming over a phone connection and Blender's software-rendered viewport may lag. No zero-lag or GPU-acceleration guarantee is made.
- Port 6080 must remain **Private**. Do not publish the noVNC port.
- Save important .blend files in the repository workspace and commit/push them so they are not lost if the Codespace is deleted.

More details: [CODESPACES_DESKTOP.md](CODESPACES_DESKTOP.md)
