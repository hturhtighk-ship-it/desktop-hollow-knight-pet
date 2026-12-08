"""Launch the Knight companion so it survives the shell that started it.

Launching the app directly makes it a child of this shell's job object, and
the runtime closes it when the agent's turn ends. Handing the shortcut to the
already-running Explorer instance (Shell.Application.ShellExecute) makes
Explorer the parent instead, so the pet keeps running independently.

Falls back to a direct launch if the shell application is unavailable.
"""

import os
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent
PYTHONW = PROJ / ".venv" / "Scripts" / "pythonw.exe"
MAIN = PROJ / "main.py"


def desktop_shortcut():
    """Path to the Desktop shortcut, if it exists."""
    import ctypes
    from ctypes import wintypes

    buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, buf)
    shortcut = Path(buf.value) / "Visual Pet.lnk"
    return shortcut if shortcut.exists() else None


def launch_via_explorer():
    """ShellExecute through Explorer, which reparents the app to the shell.

    The .lnk is used rather than the .py file: ShellExecute on a .py opens
    whatever editor is associated with it, not the interpreter.
    """
    target = desktop_shortcut()
    if target is None:
        return False
    ps = (
        "$sh = New-Object -ComObject Shell.Application; "
        f"$sh.ShellExecute('{target}', '', '{target.parent}', 'open', 0)"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def launch_direct():
    exe = str(PYTHONW if PYTHONW.exists() else sys.executable)
    ps = (
        "$sh = New-Object -ComObject Shell.Application; "
        f"$sh.ShellExecute('{exe}', '\"{MAIN}\"', '{PROJ}', 'open', 0)"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def main():
    if launch_via_explorer():
        print("launched via Explorer (survives this session)")
        return 0
    if launch_direct():
        print("launched via ShellExecute")
        return 0
    print("failed to launch")
    return 1


if __name__ == "__main__":
    sys.exit(main())
