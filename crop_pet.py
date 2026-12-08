"""Crop the Knight out of a full-screen capture for a clean delivery image.

Finds the largest connected region of the pet's pale mask colour, so the
crop follows the cat even when it has walked to a different spot.
"""

import sys
from collections import deque
from pathlib import Path

from PySide6.QtCore import QRect
from PySide6.QtGui import QGuiApplication, QImage

PROJ = Path(__file__).resolve().parent
SRC = PROJ / "desktop_capture.png"
OUT = PROJ / "pet_on_desktop.png"


def is_mask(c):
    r, g, b = c.red(), c.green(), c.blue()
    return 224 <= r <= 255 and 218 <= g <= 250 and 225 <= b <= 255


def main():
    app = QGuiApplication(sys.argv)
    img = QImage(str(SRC))
    if img.isNull():
        print("source missing")
        return 1

    w, h = img.width(), img.height()
    step = 2
    mask_pixels = set()
    for y in range(0, h, step):
        for x in range(0, w, step):
            if is_mask(img.pixelColor(x, y)):
                mask_pixels.add((x, y))

    if not mask_pixels:
        print("pet not found")
        return 1

    # largest connected cluster (4-neighbour, on the sampled grid)
    seen = set()
    best = []
    for start in mask_pixels:
        if start in seen:
            continue
        cluster = []
        queue = deque([start])
        seen.add(start)
        while queue:
            px, py = queue.popleft()
            cluster.append((px, py))
            for nx, ny in ((px + step, py), (px - step, py), (px, py + step), (px, py - step)):
                if (nx, ny) in mask_pixels and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    queue.append((nx, ny))
        if len(cluster) > len(best):
            best = cluster

    if len(best) < 50:
        print("cluster too small")
        return 1

    xs = [p[0] for p in best]
    ys = [p[1] for p in best]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    print(f"cluster: {len(best)} px, x {x0}..{x1}, y {y0}..{y1}")

    # pad sideways generously and upwards to catch the balloon and hearts
    pad_x, pad_up, pad_down = 30, 95, 18
    left = max(0, x0 - pad_x)
    top = max(0, y0 - pad_up)
    right = min(w, x1 + pad_x)
    bottom = min(h, y1 + pad_down)
    crop = QRect(left, top, right - left, bottom - top)
    img.copy(crop).save(str(OUT))
    print(f"wrote {OUT} crop {crop.width()}x{crop.height()} at ({crop.x()},{crop.y()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
