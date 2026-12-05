#!/usr/bin/env bash
set -euo pipefail

# Start a virtual X display for the desktop session.
if ! pgrep -x Xvfb >/dev/null 2>&1; then
  nohup Xvfb :1 -screen 0 1600x900x24 -ac +extension GLX +render -noreset \
    >/tmp/blender-xvfb.log 2>&1 &
fi

for _ in $(seq 1 30); do
  if [ -S /tmp/.X11-unix/X1 ]; then break; fi
  sleep 1
done
if [ ! -S /tmp/.X11-unix/X1 ]; then
  echo "Xvfb did not start; see /tmp/blender-xvfb.log" >&2
  exit 1
fi

if ! pgrep -af "startxfce4" >/dev/null 2>&1; then
  nohup env DISPLAY=:1 dbus-launch --exit-with-session startxfce4 \
    >/tmp/blender-xfce.log 2>&1 &
fi

if ! pgrep -x x11vnc >/dev/null 2>&1; then
  nohup x11vnc -display :1 -forever -shared -nopw -localhost -rfbport 5900 \
    >/tmp/blender-x11vnc.log 2>&1 &
fi

if ! pgrep -af "websockify.*6080" >/dev/null 2>&1; then
  nohup websockify --web=/usr/share/novnc/ 6080 localhost:5900 \
    >/tmp/blender-websockify.log 2>&1 &
fi

echo "Blender desktop is starting. Open forwarded port 6080 and select Connect."
if [ -n "${CODESPACE_NAME:-}" ]; then
  echo "Blender browser URL: https://${CODESPACE_NAME}-6080.app.github.dev"
fi
