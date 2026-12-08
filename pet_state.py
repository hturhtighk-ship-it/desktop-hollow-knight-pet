"""Shared helpers: state persistence, autostart registration, path setup."""

import json
import os
import sys
from pathlib import Path

APP_NAME = "VisualPet"

# The Microsoft Store build of Python virtualises writes to %APPDATA% into a
# per-package sandbox, which would be wiped by Windows cleanup. The user
# profile directory is not virtualised, so the pet's save file lives there.
APP_DIR = Path.home() / f".{APP_NAME.lower()}"
STATE_FILE = APP_DIR / "pet_state.json"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

DEFAULT_STATE = {
    "name": "The Knight",
    "fullness": 78.0,
    "happiness": 74.0,
    "energy": 88.0,
    "born": None,
    "x": None,
    "y": None,
}


def ensure_dirs():
    APP_DIR.mkdir(parents=True, exist_ok=True)


def load_state():
    ensure_dirs()
    data = dict(DEFAULT_STATE)
    try:
        if STATE_FILE.exists():
            raw = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for key in ("name", "fullness", "happiness", "energy", "born", "x", "y"):
                    if key in raw:
                        data[key] = raw[key]
    except Exception:
        pass
    # Upgrade the previous default cat name without discarding saved stats.
    if data.get("name") in (None, "", "Mimi"):
        data["name"] = "The Knight"
    if not data.get("born"):
        import time
        data["born"] = time.time()
    return data


def save_state(state):
    ensure_dirs()
    try:
        STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


LOG_FILE = APP_DIR / "pet.log"


def log(message):
    """Append a timestamped line to the pet's log file."""
    try:
        import time
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    except Exception:
        pass


_mutex_handle = None


def claim_single_instance():
    """Take the app's named mutex. Returns False if another pet is running.

    Qt's QLocalServer does not exclude a second bind on Windows (named pipes
    allow several servers on one name), so a Win32 mutex is used instead.
    """
    global _mutex_handle
    if os.name != "nt":
        return True
    try:
        import ctypes
        ERROR_ALREADY_EXISTS = 183
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        handle = kernel32.CreateMutexW(None, False, "Local\\VisualPetSingleInstance")
        if not handle:
            return True
        if kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
            kernel32.CloseHandle(ctypes.c_void_p(handle))
            return False
        _mutex_handle = ctypes.c_void_p(handle)
        return True
    except Exception:
        return True


def autostart_enabled():
    if os.name != "nt":
        return False
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ)
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        finally:
            winreg.CloseKey(key)
    except Exception:
        return False


def set_autostart(enabled):
    if os.name != "nt":
        return False
    try:
        import winreg
        # pythonw.exe keeps the console window hidden when the pet starts at
        # login; fall back to the running interpreter if it is not there.
        here = Path(__file__).resolve().parent
        pythonw = here / ".venv" / "Scripts" / "pythonw.exe"
        exe = str(pythonw if pythonw.exists() else sys.executable)
        script = str(here / "main.py")
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE)
        try:
            if enabled:
                cmd = f'"{exe}" "{script}"'
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        finally:
            winreg.CloseKey(key)
        return True
    except Exception:
        return False
