"""Render the Knight companion icon (pet.ico) from the vector mask."""

import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QGuiApplication, QIcon, QPainter, QPixmap

import pet_art

OUT = Path(__file__).resolve().parent / "pet.ico"
SIZES = [16, 24, 32, 48, 64, 128, 256]


def main():
    app = QGuiApplication(sys.argv)
    frames = []
    for size in SIZES:
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        # head fills most of the tile; leave a little padding
        pad = size * 0.04
        pet_art.draw_head_icon(painter, size - pad * 2)
        painter.end()
        frames.append(pixmap)

    # QPixmap.save with multiple sizes writes a multi-resolution .ico
    frames[-1].save(str(OUT), "ICO")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
