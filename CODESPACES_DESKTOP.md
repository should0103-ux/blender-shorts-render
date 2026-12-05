# Blender Desktop in GitHub Codespaces (Browser)

This is the no-separate-VM route. GitHub Codespaces provides a temporary cloud development machine, and this repository configures a real XFCE desktop with Blender 5.2.5 streamed into the browser using noVNC.

## Free usage and limits

GitHub Free personal accounts currently include a monthly Codespaces allowance (compute and storage). The published allowance is 120 core-hours and 15 GB-month storage. A 2-core Codespace therefore gives up to about 60 active hours in a month, subject to storage use and account eligibility. Usage stops being free when the included quota is exhausted; configure spending limits to avoid unexpected charges, or keep usage within the free quota.

Codespaces is not an always-on desktop. It can stop after inactivity and must be resumed. The browser desktop is available only while the Codespace is running.

Official details:
- https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
- https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage

## Create the Codespace

1. Open this repository on GitHub.
2. Select the **feat/blender-browser-desktop** branch (or the PR branch).
3. Open the **Code** menu, choose **Codespaces**, then **Create codespace on feat/blender-browser-desktop**.
4. Let the post-create setup finish. It downloads Blender and installs XFCE, Xvfb, x11vnc, and noVNC.
5. Codespaces forwards port **6080**. Open the forwarded port labelled **Blender Desktop (noVNC)**. It should open in a browser tab.
6. On the noVNC page, press **Connect**. Blender should start automatically in the desktop session.

If the port does not open automatically, use the Ports panel in the Codespace and open port 6080 in the browser. Keep its visibility set to **Private**.

## Project files

The repository is checked out inside the Codespace. Open the terminal in the Codespace and use the normal repository directory. Blender projects saved into the checkout can be committed and pushed to GitHub.

## Stop and resume

Stop the Codespace when finished to stop compute usage. Resume it later from the GitHub Codespaces page. Do not delete the Codespace if you want to keep its uncommitted workspace files. Push important project changes to GitHub.

## Performance notes

This setup uses a virtual display and software rendering. It provides a full Blender GUI but does not promise GPU acceleration. Large scenes and high-sample renders may be slow on the included 2-core machine. For heavier rendering, use the repository's separate GitHub Actions render workflow where its available runner quota and time limits permit.

## Security

Port 6080 is configured as **private**. Do not change it to public. The noVNC endpoint has no separate login prompt; its protection relies on GitHub's private forwarded-port access. Do not share the forwarded URL with other people.

## GitHub storage is not runner storage

Repository storage holds committed files. The Codespace's workspace is separate and temporary cloud compute/storage governed by the Codespaces quota. GitHub Actions runners are also temporary and are not suitable for an always-running interactive desktop.
