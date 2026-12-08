"""Vector artwork for the Visual Pet — a chibi cream cat drawn with QPainter.

Everything is drawn inside a local 120x120 unit box; the caller scales it to the
target size, so the pet stays crisp at any screen density and no raster assets
are required.
"""

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QPen, QPolygonF, QRegion

CREAM = QColor("#FFF0D8")
CREAM_SHADE = QColor("#F2D9B6")
OUTLINE = QColor("#5A4636")
PINK = QColor("#FF8FA8")
PINK_SOFT = QColor("#FFC6D4")
DARK = QColor("#33291F")
WHITE = QColor("#FFFFFF")
APPLE = QColor("#FF5E5B")
LEAF = QColor("#7BC96F")
BALL_A = QColor("#FF7A7A")
BALL_B = QColor("#FFFFFF")

OUTLINE_W = 3.0


def _outline_pen(width, color=OUTLINE):
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    return pen


def _stroke_path(p, path, outline_w, fill_w, color):
    """Stroke a path twice: a fat dark outline, then the colored body on top."""
    p.setBrush(Qt.NoBrush)
    p.setPen(_outline_pen(outline_w))
    p.drawPath(path)
    p.setPen(_outline_pen(fill_w, color))
    p.drawPath(path)


def _poly(points):
    return QPolygonF([QPointF(x, y) for x, y in points])


def draw_tail(p, t, mood, asleep=False):
    """Sweeping tail behind the body, curling at the tip."""
    if asleep:
        sway = 0.0
    else:
        sway = math.sin(t * 2.0) * 5 + (3 if mood == "happy" else 0)
    path = QPainterPath()
    path.moveTo(86, 96)
    path.cubicTo(106, 102, 121, 88, 119, 71)      # sweep out to the right
    path.cubicTo(118, 60, 110, 54, 103, 57)      # hook the tip back
    _stroke_path(p, path, 13, 9, CREAM)


def draw_body(p, t, asleep=False, squish=0.0):
    breathe = 0.0 if asleep else math.sin(t * 2.2) * 1.5
    w = 62 + breathe * 0.7 - squish * 3
    h = 50 + breathe + squish * 2
    cx, cy = 60.0, 86.0
    p.setPen(_outline_pen(OUTLINE_W))
    p.setBrush(QBrush(CREAM))
    p.drawEllipse(QRectF(cx - w / 2, cy - h / 2, w, h))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(CREAM_SHADE))
    p.drawEllipse(QRectF(cx - w * 0.30, cy + 1, w * 0.60, h * 0.46))


def draw_feet(p, walk_phase, walking=False, asleep=False):
    for dx, phase in ((-16, 0.0), (16, math.pi)):
        off = math.sin(walk_phase + phase) * 5 if walking else 0.0
        p.setPen(_outline_pen(2.6))
        p.setBrush(QBrush(CREAM))
        p.drawEllipse(QRectF(60 + dx - 9 + off, 104, 18, 13))


def draw_head(p, t, blink, mood, look_x, look_y, asleep=False):
    hy = 50.0 if asleep else 50.0 + math.sin(t * 2.2) * 1.2
    r = 32.0

    # ears
    p.setPen(_outline_pen(OUTLINE_W))
    p.setBrush(QBrush(CREAM))
    p.drawPolygon(_poly([(32, 30), (41, 10), (57, 24)]))
    p.drawPolygon(_poly([(88, 30), (79, 10), (63, 24)]))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(PINK))
    p.drawPolygon(_poly([(38, 28), (43, 17), (52, 25)]))
    p.drawPolygon(_poly([(82, 28), (77, 17), (68, 25)]))

    # head
    p.setPen(_outline_pen(OUTLINE_W))
    p.setBrush(QBrush(CREAM))
    p.drawEllipse(QRectF(60 - r, hy - r, r * 2, r * 2))

    # cheek blush
    blush = QColor(PINK_SOFT)
    blush.setAlpha(150)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(blush))
    p.drawEllipse(QRectF(33, hy + 6, 13, 9))
    p.drawEllipse(QRectF(74, hy + 6, 13, 9))

    draw_face(p, hy, blink, mood, look_x, look_y, asleep)


def draw_face(p, hy, blink, mood, look_x, look_y, asleep=False):
    eye_y = hy + 2
    for sx in (-12, 12):
        ex = 60 + sx
        if asleep or blink:
            path = QPainterPath()
            path.moveTo(ex - 8, eye_y)
            path.quadTo(ex, eye_y + 6, ex + 8, eye_y)
            p.setBrush(Qt.NoBrush)
            p.setPen(_outline_pen(3.0, DARK))
            p.drawPath(path)
        else:
            p.setPen(_outline_pen(2.0, OUTLINE))
            p.setBrush(QBrush(WHITE))
            p.drawEllipse(QRectF(ex - 9, eye_y - 10, 18, 20))
            px = ex + look_x * 3.0
            py = eye_y + look_y * 2.0
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(DARK))
            p.drawEllipse(QRectF(px - 5.5, py - 6, 11, 13))
            p.setBrush(QBrush(WHITE))
            p.drawEllipse(QRectF(px - 3.5, py - 4.5, 4, 4.5))
            p.drawEllipse(QRectF(px + 1.5, py + 1.5, 2.2, 2.2))
            if mood == "happy":
                p.setBrush(QBrush(QColor("#FFE9A8")))
                p.drawEllipse(QRectF(px - 7, py - 8, 5, 5))
                p.drawEllipse(QRectF(px + 2, py - 8, 5, 5))

    # nose
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(PINK))
    p.drawPolygon(_poly([(56, hy + 12), (64, hy + 12), (60, hy + 17)]))

    # mouth
    path = QPainterPath()
    p.setBrush(Qt.NoBrush)
    p.setPen(_outline_pen(2.6, DARK))
    tongue = False
    if mood == "happy":
        # open, delighted grin
        path.moveTo(48, hy + 17)
        path.quadTo(60, hy + 32, 72, hy + 17)
        path.moveTo(60, hy + 17)
        path.lineTo(60, hy + 22)
        tongue = True
    elif mood == "sad":
        path.moveTo(52, hy + 23)
        path.quadTo(60, hy + 18, 68, hy + 23)
    else:
        path.moveTo(53, hy + 19)
        path.quadTo(57, hy + 24, 60, hy + 19)
        path.quadTo(63, hy + 24, 67, hy + 19)
    p.drawPath(path)

    if tongue:
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(PINK))
        p.drawEllipse(QRectF(55, hy + 25, 10, 8))

    # whiskers
    p.setPen(_outline_pen(1.6, OUTLINE))
    for side in (-1, 1):
        for dy, ln in ((-4, 16), (2, 18)):
            p.drawLine(QPointF(60 + side * 26, hy + 12 + dy * 0.4),
                       QPointF(60 + side * (26 + ln), hy + 10 + dy))


def draw_props(p, rect, state, t):
    """Ground props that belong to the scene rather than to the cat."""
    if state == "eat":
        pass
    elif state == "play":
        bounce = abs(math.sin(t * 6)) * 16
        s = 11
        cx, cy = 100, 108 - bounce
        p.setPen(_outline_pen(2.4))
        p.setBrush(QBrush(BALL_A))
        p.drawEllipse(QRectF(cx - s, cy - s, s * 2, s * 2))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(BALL_B))
        path = QPainterPath()
        path.moveTo(cx - s, cy)
        path.quadTo(cx, cy - s, cx + s, cy)
        path.quadTo(cx, cy + s, cx - s, cy)
        p.drawPath(path)
    elif state == "sleep":
        font = QFont()
        font.setPointSizeF(8 + 1.2 * math.sin(t * 3))
        p.setFont(font)
        p.setPen(_outline_pen(2.0, "#8FA5C4"))
        p.drawText(QRectF(94, 2 - math.sin(t * 2) * 4, 26, 22),
                   int(Qt.AlignLeft | Qt.AlignTop), "z")


def draw_cat(p, rect, t, state, blink, look_x, look_y, mood, asleep=False):
    """Render the whole cat inside `rect`, bottom-aligned and centred."""
    scale = min(rect.width() / 120.0, rect.height() / 120.0)
    p.save()
    p.translate(rect.center().x() - 60 * scale, rect.bottom() - 120 * scale)
    p.scale(scale, scale)

    # ground shadow
    shadow = QColor(0, 0, 0, 45)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(shadow))
    p.drawEllipse(QRectF(32, 108, 56, 10))

    draw_props(p, rect, state, t)
    draw_tail(p, t, mood, asleep)
    walking = state == "walk"
    draw_body(p, t, asleep)
    draw_feet(p, t * 9, walking, asleep)
    draw_head(p, t, blink, mood, look_x, look_y, asleep)
    if state == "eat":
        # the snack sits in front of the muzzle
        bite = math.sin(t * 14) * 0.08
        s = 9
        cx, cy = 60, 74 + bite * 4
        p.setPen(_outline_pen(2.2))
        p.setBrush(QBrush(APPLE))
        p.drawEllipse(QRectF(cx - s, cy - s, s * 2, s * 2))
        p.setPen(_outline_pen(1.8))
        p.setBrush(QBrush(LEAF))
        p.drawEllipse(QRectF(cx + 1, cy - s - 5, 8, 4))
    p.restore()


def draw_head_icon(p, size):
    """Head-only render used for the application icon."""
    scale = size / 110.0
    p.save()
    p.scale(scale, scale)
    draw_head(p, 0.0, False, "happy", 0.0, 0.0, False)
    p.restore()


# Parts of the cat in design-space units, used to build the click target.
# Every painted pixel must fall inside one of these, otherwise the window
# region would clip it away.
_PARTS = [
    # head (including ears)
    (26, 6, 94, 86),
    # body and feet
    (25, 58, 95, 118),
    # tail
    (90, 50, 120, 93),
    # whiskers
    (12, 42, 38, 68),
    (82, 42, 108, 68),
]


def click_region(rect):
    """Region covering the drawn cat, in the same space draw_cat() paints in.

    Used as the window region so clicks land on the pet while the
    transparent space around it stays click-through.
    """
    scale = min(rect.width() / 120.0, rect.height() / 120.0)
    ox = rect.center().x() - 60 * scale
    oy = rect.bottom() - 120 * scale
    region = QRegion()
    for x1, y1, x2, y2 in _PARTS:
        region = region.united(
            QRegion(QRectF(ox + x1 * scale, oy + y1 * scale, (x2 - x1) * scale, (y2 - y1) * scale).toRect())
        )
    return region
