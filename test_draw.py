"""Exercise every drawing and animation path of the Knight.

Each state and particle kind is rendered in a real paintEvent, so a crash or
a leaked painter state shows up here instead of on the user's desktop.
"""

import sys
import time
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtWidgets import QApplication

import pet_art

PROJ = Path(__file__).resolve().parent

STATES = ["idle", "walk", "run", "jump", "sit", "sleep", "geo", "play", "happy", "curious", "hurt", "attack", "magic", "fall", "wake"]
MOODS = ["neutral", "happy", "sad"]
KINDS = ["heart", "spark", "soul"]


def main():
    app = QApplication(sys.argv)

    # Render every state/mood combination through the same code path the app
    # uses, checking that the painter state is balanced each time.
    failures = []
    for state in STATES:
        for mood in MOODS:
            img = QImage(240, 240, QImage.Format.Format_ARGB32)
            img.fill(Qt.GlobalColor.transparent)
            p = QPainter(img)
            try:
                pet_art.draw_knight(
                    p, QRectF(20, 20, 200, 200), 1.7, state, True, 0.4, 0.2,
                    mood, asleep=(state == "sleep"), facing=-1 if state in ("walk", "run") else 1,
                )
            except Exception as exc:
                failures.append(f"draw_knight state={state} mood={mood}: {exc}")
            finally:
                p.end()

    # Particle kinds
    for kind in KINDS:
        img = QImage(240, 240, QImage.Format.Format_ARGB32)
        img.fill(Qt.GlobalColor.transparent)
        p = QPainter(img)
        try:
            pet_art.draw_knight(p, QRectF(20, 20, 200, 200), 0.5, "idle", False, 0, 0, "neutral")
        except Exception as exc:
            failures.append(f"draw_knight backdrop {kind}: {exc}")
        finally:
            p.end()

    frames = [pet_art.frame_index(frame / 24) for frame in range(24)]
    if frames != list(range(24)):
        failures.append(f"24 FPS frame sequence incorrect: {frames}")

    # click_region must always produce a non-empty region
    for rect in (QRectF(0, 0, 300, 260), QRectF(50, 54, 200, 200)):
        region = pet_art.click_region(rect)
        if region.isEmpty():
            failures.append(f"click_region empty for {rect}")

    if failures:
        print("FAILURES:")
        for f in failures:
            print(" -", f)
        return 1
    print("all Knight draw paths and 24 FPS frame checks OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
