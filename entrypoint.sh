#!/usr/bin/env bash
set -euo pipefail

# ── Display setup ─────────────────────────────────────────────────────────────
# If a host X11 display is forwarded via the socket mount, use it directly.
# Otherwise fall back to a virtual framebuffer so Qt doesn't crash at startup.

if [ -z "${DISPLAY:-}" ]; then
    echo "[MYXER] No DISPLAY found — starting virtual framebuffer on :99"
    rm -f /tmp/.X99-lock
    Xvfb :99 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset &
    XVFB_PID=$!
    export DISPLAY=:99
    # Give Xvfb a moment to initialise before Qt tries to connect
    sleep 1
    echo "[MYXER] Xvfb started (PID ${XVFB_PID})"
else
    echo "[MYXER] Using host display: ${DISPLAY}"
fi

# ── Qt platform ──────────────────────────────────────────────────────────────
# Force XCB (X11) backend; avoid wayland issues inside Docker
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"

# Suppress Qt font warnings that are harmless inside a container
export QT_LOGGING_RULES="${QT_LOGGING_RULES:-qt.qpa.fonts.warning=false}"

# ── PulseAudio / ALSA ─────────────────────────────────────────────────────────
# If the host exports its PulseAudio socket we use it; otherwise sounddevice
# will fall back to ALSA or a null sink (no audio, but no crash).
if [ -n "${PULSE_SERVER:-}" ]; then
    echo "[MYXER] PulseAudio server: ${PULSE_SERVER}"
elif [ -S "/run/user/1000/pulse/native" ]; then
    export PULSE_SERVER="unix:/run/user/1000/pulse/native"
    echo "[MYXER] PulseAudio socket found: ${PULSE_SERVER}"
else
    echo "[MYXER] No PulseAudio socket — audio may be unavailable"
fi

# ── Playwright browser path ───────────────────────────────────────────────────
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-/root/.cache/ms-playwright}"

echo "[MYXER] Starting: $*"
exec "$@"
