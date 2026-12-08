r"""Render the pet's vector art to a PNG contact sheet, for visual checking.

Run:  .venv\Scripts\python.exe render_preview.py
"""

import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter

import pet_art

OUT = Path(__file__).resolve().parent / "preview.png"

STATES = [
    ("idle", "neutral", False, 0.0),
    ("idle", "happy", False, 0.0),
    ("walk", "neutral", False, 1.0),
    ("geo", "neutral", False, 0.4),
    ("jump", "happy", False, 0.2),
    ("sleep", "neutral", True, 0.0),
    ("curious", "sad", True, 0.0),
]


def main():
    app = QGuiApplication(sys.argv)
    cols = 4
    rows = 2
    cell_w, cell_h = 200, 210
    img = QImage(cols * cell_w, rows * cell_h, QImage.Format.Format_ARGB32)
    img.fill(QColor(236, 240, 245))

    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

    for index, (state, mood, asleep, phase) in enumerate(STATES):
        col, row = index % cols, index // cols
        ox, oy = col * cell_w, row * cell_h
        painter.save()
        painter.translate(ox, oy)
        pet_art.draw_knight(
            painter,
            QRectF(5, 5, 190, 190),
            phase * 3.0,
            state,
            asleep,
            0.3,
            0.0,
            mood,
            asleep=asleep,
            facing=1,
        )
        painter.restore()
        painter.setPen(QColor(90, 100, 110))
        painter.drawText(QRectF(ox, oy + cell_h - 18, cell_w, 16), int(Qt.AlignmentFlag.AlignCenter), f"{state}/{mood}")

    painter.end()
    img.save(str(OUT))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
