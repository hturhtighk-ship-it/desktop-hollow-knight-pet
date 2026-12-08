"""Vector artwork for a masked bug-knight desktop companion.
The character is drawn with QPainter and advances through 24 frames per second.
"""
import math
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QPen, QRegion

FRAME_RATE = 24
MASK = QColor("#F5F0FA")
MASK_SHADE = QColor("#D8CBE8")
OUTLINE = QColor("#11101F")
CAPE = QColor("#171629")
CAPE_MID = QColor("#25223F")
CAPE_LIGHT = QColor("#393255")
SOUL = QColor("#9DEBFF")
SOUL_CORE = QColor("#E8FCFF")
LAVENDER = QColor("#C5A9FF")


def frame_index(t, loop=True):
    """Return a 24 FPS frame; one-shot animations hold their final frame."""
    index = int(math.floor(max(0.0, t) * FRAME_RATE))
    return index % FRAME_RATE if loop else min(FRAME_RATE - 1, index)


def _pen(width=2.8, color=OUTLINE):
    result = QPen(QColor(color), width)
    result.setCapStyle(Qt.PenCapStyle.RoundCap)
    result.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return result


def _draw_horns(p, hy, sway=0.0):
    p.save()
    p.translate(0, sway)
    for side in (-1, 1):
        p.save()
        if side > 0:
            p.translate(120, 0)
            p.scale(-1, 1)
        horn = QPainterPath()
        horn.moveTo(43, hy - 7)
        horn.cubicTo(31, hy - 12, 22, hy - 26, 28, hy - 39)
        horn.cubicTo(39, hy - 36, 45, hy - 25, 48, hy - 14)
        horn.closeSubpath()
        p.setPen(_pen(2.8))
        p.setBrush(QBrush(MASK_SHADE))
        p.drawPath(horn)
        inner = QPainterPath()
        inner.moveTo(39, hy - 13)
        inner.cubicTo(30, hy - 20, 28, hy - 29, 32, hy - 34)
        inner.cubicTo(39, hy - 29, 42, hy - 22, 44, hy - 15)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(MASK))
        p.drawPath(inner)
        p.restore()
    p.restore()


def _draw_cloak(p, frame, state, offset=0.0):
    phase = frame / FRAME_RATE * math.tau
    moving = state in ("walk", "run", "jump", "play", "fall", "attack")
    wind = math.sin(phase * (2.0 if state == "run" else 1.4))
    spread = 7.0 if state == "run" else 4.0 if moving else 1.8
    cloak = QPainterPath()
    cloak.moveTo(40, 57 + offset)
    cloak.cubicTo(49, 61 + offset, 72, 60 + offset, 81, 57 + offset)
    cloak.cubicTo(84, 72 + offset, 91 + spread * wind, 91 + offset, 84, 111 + offset)
    cloak.cubicTo(75, 105 + offset, 68, 102 + offset, 61, 112 + offset)
    cloak.cubicTo(52, 103 + offset, 43, 108 + offset, 34, 112 + offset)
    cloak.cubicTo(29, 91 + offset, 37 - spread * wind, 72 + offset, 40, 57 + offset)
    cloak.closeSubpath()
    p.setPen(_pen(3.0))
    p.setBrush(QBrush(CAPE))
    p.drawPath(cloak)

    for index, shift in enumerate((-1.0, 0.0, 1.0)):
        x = 60 + shift * 13
        tail = QPainterPath()
        tail.moveTo(x - 8, 84 + offset)
        tail.cubicTo(x - 17 - wind * spread, 95 + offset,
                     x - 17 - wind * spread, 107 + offset,
                     x - 11 - wind * spread, 115 + offset)
        tail.cubicTo(x - 2, 107 + offset, x + 6, 99 + offset, x + 8, 84 + offset)
        tail.closeSubpath()
        p.setPen(_pen(1.6))
        p.setBrush(QBrush(CAPE_MID if index != 1 else CAPE_LIGHT))
        p.drawPath(tail)

    p.setPen(_pen(1.35, QColor("#51496F")))
    p.setBrush(Qt.BrushStyle.NoBrush)
    for shift in (-8, 0, 8):
        fold = QPainterPath()
        fold.moveTo(60 + shift, 67 + offset)
        fold.cubicTo(54 + shift + wind * 2, 82 + offset,
                     57 + shift - wind * 2, 94 + offset,
                     53 + shift, 103 + offset)
        p.drawPath(fold)


def _draw_mask(p, hy, frame, blink=False, mood="neutral", look_x=0.0, look_y=0.0):
    phase = frame / FRAME_RATE * math.tau
    tilt = max(-1.0, min(1.0, look_x)) * 2.2
    if mood == "curious":
        tilt -= 4.0
    elif mood == "sad":
        tilt += 2.0

    p.save()
    p.translate(60, hy)
    p.rotate(tilt)
    p.translate(-60, -hy)
    _draw_horns(p, hy, math.sin(phase) * 0.4)

    p.setPen(_pen(3.0))
    p.setBrush(QBrush(MASK))
    p.drawEllipse(QRectF(33, hy - 23, 54, 47))

    shine = QPainterPath()
    shine.moveTo(43, hy - 13)
    shine.cubicTo(50, hy - 21, 69, hy - 21, 78, hy - 12)
    p.setPen(_pen(1.8, QColor("#FFFFFF")))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(shine)

    eye_height = 17 if not blink else 8
    eye_y = hy + 1 + max(-1.0, min(1.0, look_y)) * 1.2
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor("#090914")))
    p.drawEllipse(QRectF(44, eye_y - eye_height / 2, 11, eye_height))
    p.drawEllipse(QRectF(65, eye_y - eye_height / 2, 11, eye_height))
    if not blink:
        p.setBrush(QBrush(QColor(255, 255, 255, 42)))
        p.drawEllipse(QRectF(46, eye_y - 6, 2.2, 3.2))
        p.drawEllipse(QRectF(67, eye_y - 6, 2.2, 3.2))
    p.restore()


def _draw_feet(p, phase, state, offset=0.0):
    moving = state in ("walk", "run")
    stride = math.sin(phase * (2.0 if state == "run" else 1.0)) if moving else 0.0
    lift = 4.0 if state == "run" else 2.6
    for side in (-1, 1):
        step = stride * lift * side if moving else 0.0
        x = 60 + side * 12
        foot = QPainterPath()
        foot.moveTo(x - 5, 103 + offset - max(0.0, step))
        foot.quadTo(x - 8, 109 + offset - step, x - 3, 113 + offset - step)
        foot.quadTo(x + 2, 115 + offset - step, x + 5, 109 + offset - step)
        foot.quadTo(x + 5, 104 + offset, x, 102 + offset)
        foot.closeSubpath()
        p.setPen(_pen(1.8))
        p.setBrush(QBrush(CAPE_MID))
        p.drawPath(foot)


def _draw_nail(p, frame, state):
    if state not in ("attack", "play"):
        return
    phase = frame / FRAME_RATE * math.tau
    reach = 5 + 5 * max(0.0, math.sin(phase))
    blade = QPainterPath()
    blade.moveTo(76, 77)
    blade.lineTo(104 + reach, 47)
    blade.lineTo(96 + reach, 82)
    blade.closeSubpath()
    p.setPen(_pen(2.1))
    p.setBrush(QBrush(QColor("#DCE4F5")))
    p.drawPath(blade)
    p.setPen(_pen(2.0, QColor("#8D91AC")))
    p.drawLine(QPointF(80, 80), QPointF(88, 75))


def _draw_effects(p, state, frame):
    phase = frame / FRAME_RATE * math.tau
    if state == "wake":
        p.setPen(_pen(1.4, QColor("#D8C2FF")))
        p.setBrush(QBrush(QColor("#C5A9FF")))
        p.drawEllipse(QRectF(25, 39, 3, 3))
        p.drawEllipse(QRectF(92, 44, 2.5, 2.5))
    elif state == "sleep":
        p.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p.setPen(QColor("#C5A9FF"))
        p.drawText(QRectF(83, 5 - math.sin(phase) * 2, 28, 22),
                   int(Qt.AlignmentFlag.AlignCenter), "Zz")
    elif state == "curious":
        p.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        p.setPen(QColor("#D8C2FF"))
        p.drawText(QRectF(88, 13, 22, 22),
                   int(Qt.AlignmentFlag.AlignCenter), "?")
    elif state in ("geo", "magic"):
        x = 91 + math.sin(phase) * 2
        y = 77 - abs(math.sin(phase * 0.5)) * 5
        p.setPen(_pen(1.2, QColor("#D9C7FF")))
        p.setBrush(QBrush(SOUL))
        p.drawEllipse(QRectF(x - 7, y - 7, 14, 14))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(SOUL_CORE))
        p.drawEllipse(QRectF(x - 3, y - 3, 6, 6))
        for angle in (0, math.pi / 2, math.pi, math.pi * 1.5):
            sx = x + math.cos(angle + phase) * 13
            sy = y + math.sin(angle + phase) * 13
            p.setBrush(QBrush(QColor(197, 169, 255, 170)))
            p.drawEllipse(QRectF(sx - 1.5, sy - 1.5, 3, 3))
    elif state == "happy":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor("#DCC8FF")))
        for x, y in ((30, 43), (91, 35), (94, 58), (25, 67)):
            pulse = 2 + 1.2 * math.sin(phase + x)
            p.drawEllipse(QRectF(x - pulse / 2, y - pulse / 2, pulse, pulse))


def draw_knight(p, rect, t, state, blink, look_x, look_y, mood, asleep=False, facing=1):
    """Render the full mask-and-cloak character inside a 120x120 design box."""
    scale = min(rect.width() / 120.0, rect.height() / 120.0)
    one_shot = state in ("jump", "fall", "wake")
    frame = frame_index(t, loop=not one_shot)
    phase = frame / FRAME_RATE * math.tau
    p.save()
    p.translate(rect.center().x() - 60 * scale, rect.bottom() - 120 * scale)
    p.scale(scale, scale)
    if facing < 0:
        p.translate(120, 0)
        p.scale(-1, 1)

    jump = 0.0
    if state in ("jump", "play"):
        jump = -math.sin((frame / 23.0) * math.pi) * 16.0
    elif state == "fall":
        jump = math.sin((frame / 23.0) * math.pi) * 8.0
    elif state == "wake":
        jump = (1.0 - frame / 23.0) * 4.0
    bob = math.sin(phase) * (2.1 if state in ("walk", "run") else 1.1)
    if state == "run":
        bob *= 1.6
    if state in ("sit", "sleep"):
        bob *= 0.35
    vertical = jump + bob
    head_y = 39 + vertical + (7 if state == "sit" else 10 if state == "sleep" else 0)
    cloak_offset = 1.0 if state == "sit" else 3.0 if state == "sleep" else 0.0

    shadow_width = 40 if jump else 55
    shadow_alpha = 24 if jump else 48
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor(0, 0, 0, shadow_alpha)))
    p.drawEllipse(QRectF(60 - shadow_width / 2, 111, shadow_width, 7))
    _draw_cloak(p, frame, state, vertical + cloak_offset)
    _draw_feet(p, phase, state, vertical + cloak_offset)
    _draw_mask(p, head_y, frame, blink, mood, look_x, look_y)
    _draw_nail(p, frame, state)
    _draw_effects(p, state, frame)
    p.restore()


def draw_head_icon(p, size):
    """Compact mask-and-horns icon for the companion shortcut."""
    scale = size / 110.0
    p.save()
    p.translate(size * 0.5 - 60 * scale, size * 0.5 - 42 * scale)
    p.scale(scale, scale)
    _draw_mask(p, 42, 0, False, "neutral", 0.0, 0.0)
    p.restore()


_PARTS = [(22, 2, 98, 68), (29, 54, 92, 119), (76, 42, 119, 91)]


def click_region(rect):
    """Build a click target matching the Knight's horns, mask and cloak."""
    scale = min(rect.width() / 120.0, rect.height() / 120.0)
    ox = rect.center().x() - 60 * scale
    oy = rect.bottom() - 120 * scale
    region = QRegion()
    for x1, y1, x2, y2 in _PARTS:
        region = region.united(QRegion(QRectF(
            ox + x1 * scale, oy + y1 * scale,
            (x2 - x1) * scale, (y2 - y1) * scale
        ).toRect()))
    return region
