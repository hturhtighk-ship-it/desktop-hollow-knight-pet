"""Render the pet as a standalone image over a soft backdrop.

Same vector art the app draws, so what is shown here is exactly what
appears on the desktop.
"""

import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QRadialGradient

import pet_art

PROJ = Path(__file__).resolve().parent
OUT = PROJ / "pet_showcase.png"

SIZE = 900
CELL = 300


def main():
    app = QGuiApplication(sys.argv)
    img = QImage(SIZE, SIZE, QImage.Format.Format_ARGB32)

    # soft midnight-lavender backdrop
    grad = QRadialGradient(SIZE / 2, SIZE / 2, SIZE * 0.75)
    grad.setColorAt(0.0, QColor("#24203D"))
    grad.setColorAt(1.0, QColor("#0D0B1B"))
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.fillRect(0, 0, SIZE, SIZE, grad)

    states = [
        ("idle", "neutral", False, 0.0),
        ("idle", "happy", False, 0.0),
        ("walk", "neutral", False, 0.9),
        ("geo", "neutral", False, 0.35),
        ("jump", "happy", False, 0.15),
        ("sleep", "neutral", True, 0.0),
    ]
    cols, rows = 3, 2
    for i, (state, mood, asleep, phase) in enumerate(states):
        col, row = i % cols, i // cols
        ox = col * CELL + (CELL - 240) // 2
        oy = row * (SIZE // rows) + 20
        pet_art.draw_knight(
            painter,
            QRectF(ox, oy, 240, 240),
            phase * 3.0,
            state,
            asleep,
            0.25,
            0.0,
            mood,
            asleep=asleep,
            facing=1,
        )

    painter.end()
    img.save(str(OUT))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
