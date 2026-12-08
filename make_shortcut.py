"""Create a Desktop shortcut for the masked bug-knight companion.

WScript.Shell converts paths through the system ANSI codepage, which mangles
this Desktop folder's Arabic name into "??? ?????" and fails to save. So the
shortcut is created at an ASCII staging path and then moved into place with
Unicode-safe file APIs.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJ = Path(__file__).resolve().parent
PYTHONW = PROJ / ".venv" / "Scripts" / "pythonw.exe"
MAIN = PROJ / "main.py"
ICON = PROJ / "pet.ico"


def desktop_dir() -> Path:
    """The real Desktop folder, resolved without going through ANSI."""
    import ctypes
    from ctypes import wintypes

    SHGFP_TYPE_CURRENT = 0
    CSIDL_DESKTOPDIRECTORY = 0x0010
    buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetFolderPathW(
        None, CSIDL_DESKTOPDIRECTORY, None, SHGFP_TYPE_CURRENT, buf
    )
    path = Path(buf.value)
    if path.exists():
        return path
    # OneDrive-redirected desktops also answer to the known-folder API
    buf2 = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
    ctypes.windll.shell32.SHGetKnownFolderPath(
        ctypes.c_void_p(0x1A21D912), 0, None, ctypes.byref(buf2)
    )
    return Path(buf2.value)


def main():
    # Regenerate the shortcut icon from the current Knight vector artwork.
    icon_script = PROJ / "make_icon.py"
    if icon_script.exists():
        subprocess.run([sys.executable, str(icon_script)], cwd=PROJ, check=True)

    target = PYTHONW if PYTHONW.exists() else Path(sys.executable)
    stage = Path(tempfile.gettempdir()) / "VisualPet_shortcut.lnk"
    if stage.exists():
        stage.unlink()

    ps = (
        "$s = New-Object -ComObject WScript.Shell; "
        f"$l = $s.CreateShortcut('{stage}'); "
        f"$l.TargetPath = '{target}'; "
        f"$l.Arguments = '\"{MAIN}\"'; "
        f"$l.WorkingDirectory = '{PROJ}'; "
        "$l.Description = 'The Knight - a masked bug-knight desktop companion'; "
        + (f"$l.IconLocation = '{ICON}'; " if ICON.exists() else "")
        + "$l.Save()"
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps],
        capture_output=True,
        text=True,
    )
    if not stage.exists():
        print("shortcut creation failed:")
        print(result.stdout)
        print(result.stderr)
        return 1

    dest_dir = desktop_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "Visual Pet.lnk"
    shutil.copyfile(stage, dest)
    stage.unlink()

    print(f"created: {dest}")
    print(f"size: {dest.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
