"""
Import validation test — run inside the Docker container (or a Linux venv)
to confirm that every Linux-compatible package loads without error.

Usage:
    python test_docker_imports.py
"""

import sys
import importlib

PASS = "  PASS"
FAIL = "  FAIL"
SKIP = "  SKIP"

results = []

def check(label: str, module: str, attr: str = None, expect_sys_dep: bool = False):
    """
    expect_sys_dep=True means failure is acceptable in a plain venv
    but the Dockerfile installs the required C library.
    """
    try:
        m = importlib.import_module(module)
        if attr:
            getattr(m, attr)
        results.append((PASS, label))
    except ImportError as e:
        tag = SKIP if expect_sys_dep else FAIL
        suffix = " [needs C lib — OK in Docker]" if expect_sys_dep else ""
        results.append((tag, f"{label}{suffix}: {e}"))
    except Exception as e:
        if expect_sys_dep:
            results.append((SKIP, f"{label} [needs display/C lib — OK in Docker]: {e}"))
        else:
            results.append((FAIL, f"{label} (import ok, attr error): {e}"))

def skip(label: str, reason: str):
    results.append((SKIP, f"{label}: {reason}"))

print("=" * 55)
print("  MYXER Docker Import Validation")
print("=" * 55)

# ── Core AI ────────────────────────────────────────────────────────────────
check("google-genai (new SDK)",       "google.genai")
check("google-generativeai (legacy)", "google.generativeai")

# ── UI ─────────────────────────────────────────────────────────────────────
check("PyQt6.QtCore",    "PyQt6.QtCore",    "QTimer")
check("PyQt6.QtWidgets", "PyQt6.QtWidgets", "QApplication")
check("PyQt6.QtGui",     "PyQt6.QtGui",     "QPainter")

# ── Audio ──────────────────────────────────────────────────────────────────
check("sounddevice",  "sounddevice",  expect_sys_dep=True)  # needs libportaudio2
check("pyaudio",      "pyaudio",      expect_sys_dep=True)  # needs libportaudio2

# ── Vision / screen ───────────────────────────────────────────────────────
check("cv2 (opencv)",  "cv2")
check("mss",           "mss")
check("numpy",         "numpy")

# ── Image processing ──────────────────────────────────────────────────────
check("PIL (Pillow)",  "PIL.Image", "Resampling")

# ── Web / search ──────────────────────────────────────────────────────────
check("requests",         "requests")
check("beautifulsoup4",   "bs4")
try:
    import ddgs          # noqa: F401
    results.append((PASS, "ddgs"))
except ImportError:
    try:
        import duckduckgo_search  # noqa: F401
        results.append((PASS, "duckduckgo-search (fallback)"))
    except ImportError as e:
        results.append((FAIL, f"duckduckgo search: {e}"))

# ── Browser automation ────────────────────────────────────────────────────
check("playwright.sync_api", "playwright.sync_api")

# ── Desktop automation ────────────────────────────────────────────────────
check("pyautogui",  "pyautogui",  expect_sys_dep=True)   # needs live X11 display
check("pyperclip",  "pyperclip")
check("Xlib",       "Xlib")

# ── System utilities ──────────────────────────────────────────────────────
check("psutil",               "psutil")
check("send2trash",           "send2trash")
check("youtube_transcript_api", "youtube_transcript_api")

# ── Windows-only — expected to be absent ──────────────────────────────────
skip("comtypes",   "Windows COM — not used on Linux")
skip("pycaw",      "Windows audio API — not used on Linux")
skip("win10toast", "Windows notifications — not used on Linux")
skip("pywinauto",  "Windows GUI automation — not used on Linux")

# ── Project-internal modules ──────────────────────────────────────────────
check("config.__init__",     "config")
check("memory.memory_manager", "memory.memory_manager")
check("or_client",           "or_client")
check("agent.planner",       "agent.planner")
check("agent.error_handler", "agent.error_handler")
check("agent.task_queue",    "agent.task_queue")
check("actions.web_search",  "actions.web_search")
check("actions.file_controller", "actions.file_controller")
check("actions.cmd_control", "actions.cmd_control")

# ── Print results ─────────────────────────────────────────────────────────
print()
passed = failed = skipped = 0
for status, msg in results:
    print(f"{status}  {msg}")
    if status == PASS:   passed  += 1
    elif status == FAIL: failed  += 1
    else:                skipped += 1

print()
print("─" * 55)
print(f"  Passed: {passed}   Failed: {failed}   Skipped: {skipped}")
print("─" * 55)

sys.exit(1 if failed else 0)
