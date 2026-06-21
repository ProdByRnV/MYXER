# Running MYXER with Docker — A Beginner's Guide

> Never used Docker before? That's fine. This guide explains everything from scratch.

---

## What is Docker, and why do we use it?

Imagine you build a project on your computer, and it works perfectly. But when someone else tries to run it on *their* computer, it crashes because they have a different version of Python, or they're missing a library, or they're on a different operating system.

**Docker solves this problem.** It packages your entire application — the code, the Python version, every library, every system dependency — into a single portable box called a **container**. You ship the box, not just the code. It runs identically on any machine that has Docker installed, whether that's your laptop, a friend's PC, or a cloud server.

For MYXER specifically, Docker gives us:
- **Reproducible setup** — no more "it worked on my machine"
- **Clean isolation** — MYXER's dependencies don't conflict with anything else installed on your system
- **Easy updates** — rebuild the container and everything is fresh

---

## Understanding the Docker files in this project

Before running anything, let's understand what each file does. Think of building a house: you need a blueprint, a list of materials, and a move-in plan.

### `Dockerfile` — The Blueprint

This file tells Docker *how to build the MYXER image* (think of an image as a frozen snapshot of the application, ready to run).

```
FROM python:3.12-slim          ← Start from a minimal Python 3.12 system
RUN apt-get install ...        ← Install system libraries (audio, display, etc.)
COPY requirements-linux.txt . ← Copy the package list into the container
RUN pip install ...            ← Install all Python packages
COPY . .                       ← Copy all MYXER source code in
ENTRYPOINT ["/entrypoint.sh"] ← Run this script when the container starts
CMD ["python", "main.py"]     ← Default command: start MYXER
```

You never edit this file manually unless you're adding a new system library.

---

### `requirements-linux.txt` — The Package List

This is the Linux-compatible version of MYXER's Python dependencies. The original `requirements.txt` contains Windows-only packages (like `win10toast`, `pycaw`) that don't exist on Linux. This file has those stripped out so the Docker build doesn't fail.

| Kept (works on Linux) | Removed (Windows only) |
|---|---|
| PyQt6, sounddevice, opencv | comtypes |
| google-genai, requests | pycaw |
| pyautogui, playwright | win10toast |
| numpy, Pillow, psutil | pywinauto, pygetwindow |

---

### `docker-compose.yml` — The Move-In Plan

`docker-compose.yml` is a configuration file that defines *how to run* the container. Instead of typing a very long `docker run` command every time, you just type `docker compose up`.

Here's what it configures, in plain English:

```yaml
services:
  myxer:
    build: .               # Build the image from the Dockerfile in this folder

    environment:
      - DISPLAY=...        # Tell Qt which screen to draw on (your monitor)
      - QT_QPA_PLATFORM=xcb  # Use X11 (Linux display system)

    volumes:
      - /tmp/.X11-unix:... # Mount the display socket so the window appears on your screen
      - /run/user/1000/pulse:... # Mount audio socket so you can hear MYXER
      - myxer_config:...   # Persistent folder for your API keys (survives container restarts)
      - myxer_memory:...   # Persistent folder for MYXER's long-term memory

    devices:
      - /dev/video0:...    # Give the container access to your webcam

    restart: unless-stopped  # Auto-restart if MYXER crashes
```

**What are volumes?** A volume is a folder that is shared between your computer and the container. Even if you delete the container, the data in volumes (your API keys, MYXER's memory) is safe on your computer.

---

### `entrypoint.sh` — The Startup Script

This script runs every time the container starts, before MYXER launches. It does three things:

1. **Display** — If you forwarded your monitor (via `$DISPLAY`), it uses it. If not, it starts a virtual screen (`Xvfb`) so Qt doesn't crash.
2. **Audio** — Tries to connect to your computer's PulseAudio sound server so MYXER can speak and hear you.
3. **Playwright** — Points the browser automation tool to Chromium's location inside the container.

You never need to edit this file.

---

### `.dockerignore` — What to Leave Out

Just like `.gitignore` tells Git which files to ignore, `.dockerignore` tells Docker which files to *not* copy into the image. This makes the build faster and keeps secrets out of the container.

Key exclusions:
- `config/api_keys.json` — Your API keys are **never** baked into the image. They're provided at runtime via a volume.
- `memory/long_term.json` — MYXER's memory is stored in a volume, not the image.
- `__pycache__/`, `.git/`, `venv/` — Not needed inside the container.

---

### `test_docker_imports.py` — The Health Check

A test script that verifies every Python package imported by MYXER is available. Run it inside a running container to confirm the build is healthy:

```bash
docker compose exec myxer python test_docker_imports.py
```

---

## Step-by-step setup

### Step 1 — Install Docker

Docker is a free tool. Install it for your OS:

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2

# Add yourself to the docker group so you don't need sudo every time
sudo usermod -aG docker $USER

# Log out and log back in for the group change to take effect
```

**Windows:**
Download and install **Docker Desktop** from: https://www.docker.com/products/docker-desktop

**macOS:**
Download and install **Docker Desktop** from: https://www.docker.com/products/docker-desktop

After installing, verify it works:
```bash
docker --version
# Should print something like: Docker version 24.0.5
```

---

### Step 2 — Allow Docker to use your screen (Linux only)

MYXER has a graphical window (the HUD). For it to appear on your Linux desktop, Docker needs permission to draw on your screen:

```bash
xhost +local:docker
```

> This command tells your display server "it's okay for local Docker containers to show windows." You need to run this once per login session. On Windows/Mac, Docker Desktop handles this automatically.

---

### Step 3 — Build the Docker image

Navigate to the MYXER project folder and build:

```bash
cd /path/to/MYXER
docker compose build
```

This will:
1. Download the Python 3.12 base image (~50 MB)
2. Install ~30 system packages (audio libs, display libs, etc.)
3. Install ~80 Python packages
4. Download Playwright's Chromium browser
5. Copy all MYXER source code into the image

**This takes 5–15 minutes the first time.** Subsequent builds are faster because Docker caches layers.

You'll see output like:
```
 => [1/7] FROM docker.io/library/python:3.12-slim
 => [2/7] RUN apt-get update && apt-get install -y ...
 => [3/7] COPY requirements-linux.txt .
 => [4/7] RUN pip install ...
 => [5/7] RUN playwright install chromium ...
 => [6/7] COPY . .
 => exporting to image
```

If it ends with `=> exporting to image` and no errors, the build succeeded.

---

### Step 4 — Run MYXER

```bash
docker compose up
```

On **first launch**, you'll see MYXER's setup window asking for:
1. Your **Gemini API Key** — get it free at https://aistudio.google.com/app/apikey
2. Your **OpenRouter API Key** — get it free at https://openrouter.ai/keys
3. Your **OS selection** — choose Linux

Enter your keys and click "INITIALISE SYSTEMS." MYXER will save them to the `myxer_config` volume — you'll never need to enter them again.

To run in the background (detached mode):
```bash
docker compose up -d
```

---

### Step 5 — Stop MYXER

```bash
docker compose down
```

Your API keys and memory are safe in volumes — they persist across stops.

---

## Common commands

| What you want to do | Command |
|---|---|
| Build the image | `docker compose build` |
| Start MYXER | `docker compose up` |
| Start in background | `docker compose up -d` |
| Stop MYXER | `docker compose down` |
| See live logs | `docker compose logs -f` |
| Open a shell inside the container | `docker compose exec myxer bash` |
| Run the import health check | `docker compose exec myxer python test_docker_imports.py` |
| Rebuild after code changes | `docker compose build --no-cache && docker compose up` |
| Delete everything (including volumes) | `docker compose down -v` |

> `docker compose down -v` deletes your saved API keys and memory too. Only use it if you want a completely fresh start.

---

## How the display and audio work inside Docker

This is the trickiest part of running a GUI app in Docker on Linux, so here's a plain-English explanation.

### Display (X11 forwarding)

Linux uses a display system called **X11**. Every application that draws a window connects to an X11 server (like a display manager) through a special file called a socket, located at `/tmp/.X11-unix/X0`.

In `docker-compose.yml`, we mount this socket into the container:
```yaml
volumes:
  - /tmp/.X11-unix:/tmp/.X11-unix
```

And we tell the container which display to use:
```yaml
environment:
  - DISPLAY=:0
```

So when PyQt6 (MYXER's UI framework) tries to draw a window, it connects through that socket to your real monitor. The window appears on your desktop exactly as if it were a normal app.

If no display is available (e.g., on a headless server), `entrypoint.sh` automatically starts **Xvfb** — a virtual framebuffer. It's a fake, invisible screen. MYXER still runs; you just can't see the window.

### Audio (PulseAudio forwarding)

Linux audio usually runs through **PulseAudio**, a sound server. Applications connect to it through a socket at `/run/user/1000/pulse/native`.

We mount this into the container:
```yaml
volumes:
  - /run/user/1000/pulse:/run/user/1000/pulse
```

This lets MYXER's microphone (sounddevice) and speaker output (also sounddevice) connect to your real sound card. MYXER can hear you speak and play audio responses.

---

## Troubleshooting

### "Cannot connect to the Docker daemon"
Docker service isn't running. Start it:
```bash
sudo systemctl start docker
```

### The window doesn't appear on screen
You forgot to allow display access:
```bash
xhost +local:docker
```
Then restart the container: `docker compose down && docker compose up`

### "No audio" / MYXER can't hear me
Your PulseAudio socket might be at a different path. Check it:
```bash
echo $XDG_RUNTIME_DIR
# Usually /run/user/1000 — the 1000 is your user ID
id -u   # Shows your user ID
```

If your user ID is not `1000`, edit `docker-compose.yml` and replace `/run/user/1000/pulse` with `/run/user/YOUR_ID/pulse`.

### Webcam not found (`/dev/video0`)
If you don't have a webcam, or it's at a different device path, remove or edit the `devices` section in `docker-compose.yml`:
```yaml
# devices:
#   - /dev/video0:/dev/video0
```

### Build fails on a package
Rebuild without the cache so Docker doesn't use a stale layer:
```bash
docker compose build --no-cache
```

### MYXER starts but crashes immediately
Run the import health check to see which package is missing:
```bash
docker compose run --rm myxer python test_docker_imports.py
```

### I forgot/need to reset my API keys
Delete the config volume (keys only, memory is separate):
```bash
docker compose down
docker volume rm myxer_myxer_config
docker compose up
```
MYXER will show the setup wizard again.

---

## What data persists between runs?

Docker containers are stateless by default — when you delete a container, everything inside it is gone. Volumes solve this.

| Data | Where it's stored | Persists? |
|---|---|---|
| API keys | `myxer_config` Docker volume | Yes |
| MYXER's memory of you | `myxer_memory` Docker volume | Yes |
| Python packages | Inside the image | Yes (until you rebuild) |
| Uploaded files | Inside the container | No (deleted on `down`) |

To see your volumes:
```bash
docker volume ls
# myxer_myxer_config
# myxer_myxer_memory
```

To see where they're actually stored on your disk:
```bash
docker volume inspect myxer_myxer_config
# Shows the "Mountpoint" path on your host
```

---

## Quick reference: Docker concepts in plain English

| Docker term | Plain English |
|---|---|
| **Image** | A frozen snapshot of the app and all its dependencies. Like a template. |
| **Container** | A running instance of an image. Like a copy of the template that's alive. |
| **Volume** | A folder shared between your computer and the container. Data survives container deletion. |
| **Build** | The process of creating an image from a Dockerfile. |
| **Compose** | A tool to manage multi-container apps using a YAML config file. |
| **Dockerfile** | The recipe for building an image. |
| **docker-compose.yml** | The instructions for running the image (ports, volumes, env vars, etc.). |
| **Layer** | Each `RUN` command in a Dockerfile creates a layer. Docker caches layers so rebuilds are fast. |
| **Registry** | A place to store and share images. Docker Hub is the public one. |
