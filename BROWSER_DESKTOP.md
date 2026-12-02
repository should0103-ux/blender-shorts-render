# Full Blender Desktop in a Browser

This setup runs the **actual Blender GUI** in an Ubuntu XFCE desktop streamed to a modern browser. Blender 5.2.5 is installed when the Docker image is built; the running container keeps its desktop profile and project files across restarts.

## Important: GitHub is the source of truth, not the computer

A GitHub repository cannot host a permanently running graphical desktop. You need a Linux x86-64 machine (cloud VM or your own always-on computer) with Docker Engine and Docker Compose. GitHub stores the configuration and project files; the machine runs Blender.

A fresh GitHub Actions runner is temporary, so it is not the right place for a persistent interactive desktop.

## Requirements

- Linux x86-64 host with Docker Engine and Docker Compose v2
- At least 4 CPU cores and 8 GB RAM for basic GUI work; 16 GB RAM or more is preferable for larger scenes
- More memory and a supported GPU can improve heavier viewport/render workloads
- A current browser with HTTPS support

## First-time setup on the Linux host

1. Clone this repository on the host and enter its directory.
2. Copy the example environment file:
   `cp .env.browser.example .env.browser`
3. Edit `.env.browser` and replace `WEBTOP_PASSWORD` with a long, unique password. Do not commit the real `.env.browser` file.
4. Build and start the desktop:
   `docker compose --env-file .env.browser -f compose.browser.yml up -d --build`
5. Check startup:
   `docker compose --env-file .env.browser -f compose.browser.yml logs -f blender-desktop`

The desktop listens on the host's loopback interface only at port 3001. Open `https://localhost:3001` from the host itself, or use a secure SSH tunnel from your own computer:

```bash
ssh -L 3001:127.0.0.1:3001 YOUR_LINUX_USER@YOUR_SERVER
```

Keep that tunnel open, then open `https://localhost:3001` in your browser. The service uses a self-signed certificate by default, so the browser may show a certificate warning for this local tunnel.

## Using Blender

- Open the desktop application menu and launch **Blender**.
- The repository is mounted inside the desktop at `/workspace/blender-shorts-render`.
- Save working files in that mounted folder if you want them available in the Git checkout.
- The desktop profile and settings live in the persistent Docker volume `blender_desktop_config`.

Verify the installed version in a desktop terminal with:

```bash
blender --version
```

## Start, stop, update

```bash
# Stop the desktop without deleting saved data
docker compose --env-file .env.browser -f compose.browser.yml down

# Start it again
docker compose --env-file .env.browser -f compose.browser.yml up -d

# Rebuild after changing the Blender version or Dockerfile
docker compose --env-file .env.browser -f compose.browser.yml up -d --build
```

The named `blender_desktop_config` volume is not removed by `down`. Do not use `down -v` unless you intentionally want to delete the saved desktop profile.

## Security

This desktop includes a terminal with elevated capabilities inside the container. The compose file deliberately binds the service to `127.0.0.1`, not a public network interface. Use an SSH tunnel or a private VPN to reach it. Do not change the port binding to `0.0.0.0` or expose port 3001 directly to the internet. For a public deployment, put it behind a properly configured HTTPS reverse proxy with strong authentication.

## What this repository setup does not do

- It does not create or pay for a cloud VM.
- It does not make GitHub Actions runners persistent.
- It does not start a desktop just by opening the GitHub repository.
- It does not guarantee GPU acceleration; that depends on the host GPU, drivers, and Docker runtime configuration.
