FROM python:3.12-slim

LABEL maintainer="MYXER" \
      description="M.Y.X.E.R — AI Assistant (Linux container)"

# ── System dependencies ───────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Build tools (needed to compile pyaudio against PortAudio headers)
    build-essential python3-dev \
    # PortAudio (sounddevice + pyaudio runtime & compile-time)
    portaudio19-dev libportaudio2 \
    # ALSA & PulseAudio client libs
    libasound2 libpulse0 \
    # Qt6 XCB platform plugin dependencies
    # (PyQt6 from pip bundles its own Qt6 SOs, but needs these X11 shims)
    libxcb1 libxcb-util1 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
    libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-sync1 \
    libxcb-xfixes0 libxcb-xinerama0 libxcb-xkb1 libxkbcommon-x11-0 \
    libx11-xcb1 libglib2.0-0 libdbus-1-3 \
    libfontconfig1 libfreetype6 libxrender1 libxi6 libxtst6 \
    libxkbcommon0 libxext6 libsm6 \
    # OpenCV runtime
    libgl1 libglib2.0-0 \
    # Virtual framebuffer (headless fallback when no host display)
    xvfb x11-utils xauth \
    # Clipboard support (pyperclip)
    xclip xsel \
    # Fonts (Qt text rendering)
    fonts-dejavu-core fonts-liberation \
    # Chromium deps for Playwright (installs via playwright itself too,
    # but some base libs need to be present first)
    libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libxcomposite1 \
    libxdamage1 libxfixes3 libgbm1 libpango-1.0-0 libpangocairo-1.0-0 \
    # Misc
    wget curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# ── Python environment ────────────────────────────────────────────────────────
WORKDIR /app

# Copy requirements early so Docker cache is reused if deps don't change
COPY requirements-linux.txt .

RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements-linux.txt

# Install Playwright's Chromium browser (tries --with-deps first,
# then falls back to just the browser if deps are already satisfied)
RUN playwright install chromium --with-deps 2>/dev/null || \
    playwright install chromium

# ── Application code ──────────────────────────────────────────────────────────
COPY . .

# Persistent runtime directories (will be overridden by volume mounts)
RUN mkdir -p /app/config /app/memory

# ── Entrypoint ────────────────────────────────────────────────────────────────
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["python", "main.py"]
