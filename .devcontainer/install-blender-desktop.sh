#!/usr/bin/env bash
set -euo pipefail

BLENDER_VERSION="5.2.5"
BLENDER_SERIES="Blender5.2"
BLENDER_DIR="/opt/blender"

sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  ca-certificates curl xz-utils \
  xvfb xfce4 xfce4-terminal dbus-x11 \
  x11vnc novnc websockify \
  libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 \
  libxkbcommon0 libsm6 libxrandr2 libxinerama1 libxcursor1 \
  libegl1 libglib2.0-0 libfontconfig1 libfreetype6 libgomp1 libdbus-1-3

sudo mkdir -p "$BLENDER_DIR"
curl -fsSL "https://download.blender.org/release/${BLENDER_SERIES}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" -o /tmp/blender.tar.xz
sudo tar -xJf /tmp/blender.tar.xz --strip-components=1 -C "$BLENDER_DIR"
sudo ln -sf "$BLENDER_DIR/blender" /usr/local/bin/blender
rm -f /tmp/blender.tar.xz

mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/blender.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Blender
Exec=/usr/local/bin/blender
X-GNOME-Autostart-enabled=true
DESKTOP

echo "Blender $BLENDER_VERSION and XFCE/noVNC desktop installed."
