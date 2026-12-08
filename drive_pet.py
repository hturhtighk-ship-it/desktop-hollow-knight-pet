"""Interact with the running pet using real mouse input on the real screen.

Reads the pet's saved position, converts it to screen coordinates, then
double-clicks the Knight and captures the result.
"""

import ctypes
import sys
import time
from pathlib import Path

from PySide6.QtGui import QGuiApplication

PROJ = Path(__file__).resolve().parent
OUT = PROJ / "pet_interaction.png"
STATE = Path.home() / ".visualpet" / "pet_state.json"

user32 = ctypes.windll.user32
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010

# Window layout constants (must match main.py)
WINDOW_W, WINDOW_H, PET_SIZE = 300, 260, 200


def pet_head_screen_pos():
    """Screen coordinates of the cat's head, from the saved window position."""
    import json
    data = json.loads(STATE.read_text(encoding="utf-8"))
    wx, wy = data.get("x"), data.get("y")
    if wx is None or wy is None:
        return None
    pet_top = WINDOW_H - PET_SIZE - 6
    scale = PET_SIZE / 120.0
    head_local_y = pet_top + 50 * scale      # head centre in the design box
    return int(wx + WINDOW_W / 2), int(wy + head_local_y)


def click(x, y, button="left", times=1):
    flags_move = MOUSEEVENTF_MOVE
    if button == "left":
        down, up = MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP
    else:
        down, up = MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP
    for _ in range(times):
        user32.SetCursorPos(x, y)
        time.sleep(0.08)
        user32.mouse_event(flags_move, 0, 0, 0, 0)
        user32.mouse_event(down, 0, 0, 0, 0)
        time.sleep(0.04)
        user32.mouse_event(up, 0, 0, 0, 0)
        time.sleep(0.06)


def main():
    app = QGuiApplication(sys.argv)

    pos = pet_head_screen_pos()
    if not pos:
        print("no saved position yet")
        return 1
    x, y = pos
    print(f"Knight mask at screen ({x},{y})")

    # double-click = pet the pet (hearts + happiness)
    click(x, y, "left", times=2)
    time.sleep(0.8)

    screen = QGuiApplication.primaryScreen()
    screen.grabWindow(0).save(str(OUT))
    print(f"wrote {OUT}")

    import json
    print("state:", json.loads(STATE.read_text(encoding='utf-8')).get("happiness"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
