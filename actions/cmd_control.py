# actions/cmd_control.py
import platform
import subprocess

_OS = platform.system()


def cmd_control(
    parameters: dict,
    response=None,
    player=None,
    session_memory=None,
) -> str:
    params  = parameters or {}
    task    = params.get("task", "").strip()
    visible = params.get("visible", False)

    if not task:
        return "Please provide a task description, sir."

    if player:
        player.write_log(f"[cmd] {task[:60]}")

    command = _task_to_command(task)
    if not command:
        return f"Could not determine a command for: {task}"

    print(f"[CmdControl] Running: {command!r}")

    try:
        if _OS == "Windows" and visible:
            subprocess.Popen(f'start cmd /k "{command}"', shell=True)
            return f"Opened terminal and ran: {command}"

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout.strip()
        error  = result.stderr.strip()

        if result.returncode == 0:
            return output or "Command completed successfully."
        return f"Command failed: {error or 'non-zero exit code'}"

    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds."
    except Exception as e:
        return f"Failed to run command: {e}"


def _task_to_command(task: str) -> str:
    try:
        from or_client import client
        os_name = {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}.get(_OS, _OS)
        system_prompt = (
            f"You are a {os_name} shell expert. "
            "Convert the user task into a single shell command. "
            "Return ONLY the command — no explanation, no markdown, no backticks."
        )
        return client.chat(task, system=system_prompt).strip().strip("`").strip()
    except Exception as e:
        print(f"[CmdControl] AI command generation failed: {e}")
        return _direct_parse(task)


def _direct_parse(task: str) -> str:
    """Minimal fallback for common open-file patterns."""
    t = task.lower()
    words = task.split()

    for word in words:
        if "." in word and not word.startswith("-"):
            fname = word.strip("\"'")
            if "notepad" in t or ".txt" in t:
                if _OS == "Windows":
                    return f'notepad "{fname}"'
                elif _OS == "Darwin":
                    return f'open -a TextEdit "{fname}"'
                return f'gedit "{fname}"'
            if _OS == "Darwin":
                return f'open "{fname}"'
            if _OS == "Linux":
                return f'xdg-open "{fname}"'
    return ""
