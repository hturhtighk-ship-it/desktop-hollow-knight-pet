"""Capture the whole screen so the pet can be verified where it actually is."""

import sys
from pathlib import Path

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QGuiApplication, QPixmap

OUT = Path(__file__).resolve().parent / "desktop_capture.png"


def main():
    app = QGuiApplication(sys.argv)
    screen = QGuiApplication.primaryScreen()
    pixmap = screen.grabWindow(0)
    if pixmap.isNull():
        print("grab failed")
        return 1
    path = OUT.with_suffix(".full.png")
    pixmap.save(str(path))
    print(f"screen size: {pixmap.width()}x{pixmap.height()}")

    # also report any top-level windows Qt can see (the pet shows as a tool window)
    for w in app.allWindows():
        geo = w.geometry()
        print(f"window: '{w.windowTitle() or '(untitled)'}' visible={w.isVisible()} "
              f"pos=({geo.x()},{geo.y()}) size={geo.width()}x{geo.height()}")

    OUT.write_bytes(b"")  # placeholder so the path exists
    path.replace(OUT)
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
