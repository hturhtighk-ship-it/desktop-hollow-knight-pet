"""Visual Pet — a desktop companion that lives on your screen.

A frameless, always-on-top transparent window with a hand-drawn vector cat
that wanders the bottom of your desktop, gets hungry, sleepy and bored, and
reacts when you feed it, play with it or pet it.
"""

import math
import os
import random
import sys
import time
import traceback
from pathlib import Path

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QAction,
    QColor,
    QCursor,
    QFont,
    QFontMetrics,
    QGuiApplication,
    QPainter,
    QPainterPath,
    QPen,
    QRegion,
)
from PySide6.QtWidgets import QApplication, QInputDialog, QMenu, QWidget

import pet_art
from pet_state import (
    autostart_enabled,
    claim_single_instance,
    load_state,
    log,
    save_state,
    set_autostart,
)

TICK_MS = 33
WINDOW_W = 300
WINDOW_H = 260
PET_SIZE = 200

IDLE_LINES = [
    "Working on something? I'll keep you company.",
    "Just hanging out on your desktop.",
    "This corner of the screen is mine now.",
    "Tap me if you need a break.",
]
HUNGRY_LINES = [
    "I'm starving... 🍎",
    "Feed me? Pretty please?",
    "My tummy is making noises.",
]
SLEEPY_LINES = [
    "So sleepy... 😴",
    "Is it bedtime already?",
]
HAPPY_LINES = [
    "You're the best! ♥",
    "That feels great!",
    "More play! More play!",
]
PLAY_LINES = [
    "Wheee! 🎾",
    "Catch me if you can!",
]
PET_LINES = [
    "Purrrr~ ♥",
    "Right there! ♥",
    "That tickles! ♥",
]
BORE_LINES = [
    "Let's play! 🎾",
    "Any games?",
]


class Bubble:
    """A short speech balloon anchored above the pet."""

    def __init__(self, text, life=3.2):
        self.text = text
        self.life = life
        self.max_life = life


class Particle:
    """Floating emoji-ish bits: hearts, sparkles, crumbs."""

    def __init__(self, kind, x, y, vx, vy, life, size):
        self.kind = kind
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.size = size
        self.spin = random.uniform(-0.02, 0.02)
        self.angle = random.uniform(0, math.tau)


class PetWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(WINDOW_W, WINDOW_H)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setMouseTracking(True)

        self.data = load_state()
        self.state = "idle"
        self.state_timer = 0.0
        self.next_action = 4.0
        self.blink_timer = random.uniform(1.5, 4.0)
        self.blinking = False
        self.t = 0.0
        self.particles = []
        self.bubble = None
        self.dragging = False
        self.drag_offset = QPoint()
        self.walk_dir = 1
        self.mood = "neutral"
        self.last_save = 0.0
        self.mouse_look = (0.0, 0.0)
        self._mask_region = QRegion()
        self._mask_tick = 0

        screen = QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        start_x = self.data.get("x")
        start_y = self.data.get("y")
        if not isinstance(start_x, int) or not isinstance(start_y, int):
            start_x = geo.right() - WINDOW_W - 60
            start_y = self._rest_y(geo)
        self.move(start_x, start_y)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(TICK_MS)

    def _rest_y(self, geo=None):
        """Y that puts the pet's feet on the bottom edge of the screen."""
        geo = geo or self.screen_geom()
        pet_bottom_offset = WINDOW_H - 6
        return geo.bottom() - pet_bottom_offset - 4

    # ---------------------------------------------------------------- helpers
    def pet_rect(self):
        return QRectF((WINDOW_W - PET_SIZE) / 2, WINDOW_H - PET_SIZE - 6, PET_SIZE, PET_SIZE)

    def screen_geom(self):
        screen = QGuiApplication.screenAt(self.cursor().pos()) or QGuiApplication.primaryScreen()
        return screen.availableGeometry()

    def set_state(self, state, duration):
        self.state = state
        self.state_timer = duration

    def say(self, text, life=3.2):
        self.bubble = Bubble(text, life)

    def spawn(self, kind, count=5):
        cx = WINDOW_W / 2
        cy = WINDOW_H - PET_SIZE * 0.55
        for _ in range(count):
            self.particles.append(
                Particle(
                    kind,
                    cx + random.uniform(-28, 28),
                    cy + random.uniform(-14, 10),
                    random.uniform(-22, 22),
                    random.uniform(-70, -34),
                    random.uniform(1.0, 1.7),
                    random.uniform(13, 21),
                )
            )

    # ------------------------------------------------------------ interaction
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_offset = event.globalPosition().toPoint() - self.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.state_timer = 0.0
            self.state = "idle"

    def mouseMoveEvent(self, event):
        self.mouse_look = self._look_at(event.globalPosition().toPoint())
        if self.dragging:
            target = event.globalPosition().toPoint() - self.drag_offset
            geo = self.screen_geom()
            x = max(geo.left(), min(geo.right() - WINDOW_W + 40, target.x()))
            y = max(geo.top(), min(geo.bottom() - 60, target.y()))
            self.move(x, y)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)

    def mouseDoubleClickEvent(self, event):
        self.pet_the_pet()

    def _look_at(self, global_pos):
        centre = self.mapToGlobal(QPoint(WINDOW_W // 2, WINDOW_H - int(PET_SIZE * 0.55)))
        dx = global_pos.x() - centre.x()
        dy = global_pos.y() - centre.y()
        span = 160.0
        lx = max(-1.0, min(1.0, dx / span))
        ly = max(-1.0, min(1.0, dy / span))
        return (lx, ly)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet(
            "QMenu{background:#FFF7EC;color:#4A3B30;border:1px solid #D9C3A5;"
            "border-radius:10px;padding:6px;}QMenu::item{padding:7px 22px;border-radius:7px;}"
            "QMenu::item:selected{background:#FFD9A8;}"
        )
        name = self.data.get("name", "Mimi")
        head = menu.addAction(f"♥ {name} ♥")
        head.setEnabled(False)
        menu.addSeparator()
        menu.addAction("🍎  Feed").triggered.connect(self.feed)
        menu.addAction("🎾  Play").triggered.connect(self.play)
        menu.addAction("💛  Pet").triggered.connect(self.pet_the_pet)
        if self.state == "sleep":
            menu.addAction("☀️  Wake up").triggered.connect(self.wake_up)
        else:
            menu.addAction("😴  Go to sleep").triggered.connect(self.go_to_sleep)
        menu.addSeparator()
        menu.addAction("📊  Show stats").triggered.connect(self.show_stats)
        menu.addAction("✏️  Rename...").triggered.connect(self.rename_pet)
        auto = QAction("🚀  Start with Windows", menu)
        auto.setCheckable(True)
        auto.setChecked(autostart_enabled())
        auto.toggled.connect(self.toggle_autostart)
        menu.addAction(auto)
        menu.addAction("♻️  Reset pet").triggered.connect(self.reset_pet)
        menu.addSeparator()
        menu.addAction("❌  Quit").triggered.connect(self.quit_app)
        menu.exec(event.globalPos())

    # --------------------------------------------------------------- actions
    def feed(self):
        self.data["fullness"] = min(100.0, self.data["fullness"] + 32.0)
        self.data["happiness"] = min(100.0, self.data["happiness"] + 6.0)
        self.set_state("eat", 3.0)
        self.say(random.choice(["Yummy! Thank you! 🍎", "That's the good stuff.", "More, please! 🍎"]))
        self.spawn("crumb", 6)

    def play(self):
        self.data["happiness"] = min(100.0, self.data["happiness"] + 18.0)
        self.data["energy"] = max(0.0, self.data["energy"] - 6.0)
        self.set_state("play", 3.6)
        self.say(random.choice(PLAY_LINES))
        self.spawn("spark", 5)

    def pet_the_pet(self):
        self.data["happiness"] = min(100.0, self.data["happiness"] + 10.0)
        self.set_state("happy", 1.8)
        self.say(random.choice(PET_LINES))
        self.spawn("heart", 6)

    def go_to_sleep(self):
        self.set_state("sleep", 999.0)
        self.say(random.choice(SLEEPY_LINES))

    def wake_up(self):
        self.set_state("idle", 1.0)
        self.say("I'm awake! ☀️")

    def show_stats(self):
        self.say(
            f"🍎 {int(self.data['fullness'])}%   "
            f"💛 {int(self.data['happiness'])}%   "
            f"⚡ {int(self.data['energy'])}%",
            life=4.5,
        )

    def rename_pet(self):
        name, ok = QInputDialog.getText(self, "Rename your pet", "New name:", text=self.data.get("name", "Mimi"))
        if ok and name.strip():
            self.data["name"] = name.strip()[:24]
            self.say(f"I'm {self.data['name']} now! ♥")

    def toggle_autostart(self, enabled):
        set_autostart(enabled)
        self.say("I'll be here when you log in. 🚀" if enabled else "I won't start with Windows.")

    def reset_pet(self):
        self.data["fullness"] = 80.0
        self.data["happiness"] = 80.0
        self.data["energy"] = 90.0
        self.say("Fresh start! ✨")

    def quit_app(self):
        save_state(self.data)
        QApplication.quit()

    # ------------------------------------------------------------ simulation
    def tick(self):
        dt = TICK_MS / 1000.0
        self.t += dt
        now = time.time()

        try:
            if not self.dragging:
                self._decay(dt)
                self._brain(dt)
            self._update_state(dt)
            self._update_particles(dt)
            self._update_blink(dt)
            self._update_bubble(dt)
            self._update_mood()
        except Exception:
            traceback.print_exc()
            log("error in tick: " + traceback.format_exc(limit=3))

        if now - self.last_save > 10.0:
            self.last_save = now
            self.data["x"] = self.x()
            self.data["y"] = self.y()
            save_state(self.data)

        self.update()
        self._sync_mask()

    def _decay(self, dt):
        asleep = self.state == "sleep"
        rate = 0.25 if asleep else 1.0
        self.data["fullness"] = max(0.0, self.data["fullness"] - 0.22 * dt * rate)
        self.data["happiness"] = max(0.0, self.data["happiness"] - 0.13 * dt * rate)
        if asleep:
            self.data["energy"] = min(100.0, self.data["energy"] + 1.9 * dt)
        else:
            self.data["energy"] = max(0.0, self.data["energy"] - 0.16 * dt)

    def _brain(self, dt):
        self.next_action -= dt
        if self.state == "sleep":
            if self.data["energy"] >= 99.0:
                self.wake_up()
            return
        if self.state_timer > 0:
            return
        if self.next_action > 0:
            return
        self.next_action = random.uniform(5.0, 11.0)

        fullness = self.data["fullness"]
        happiness = self.data["happiness"]
        energy = self.data["energy"]

        if energy < 18.0:
            self.go_to_sleep()
            return
        if fullness < 26.0:
            self.set_state("idle", 3.0)
            self.say(random.choice(HUNGRY_LINES))
            self.spawn("crumb", 3)
            return
        if happiness < 30.0:
            self.play()
            return
        if random.random() < 0.45:
            self.set_state("walk", random.uniform(2.0, 5.0))
            self.walk_dir = random.choice((-1, 1))
        else:
            self.set_state("idle", random.uniform(2.5, 5.0))
            if random.random() < 0.35:
                self.say(random.choice(IDLE_LINES))

    def _update_state(self, dt):
        if self.state_timer > 0:
            self.state_timer -= dt
            if self.state_timer <= 0 and self.state != "sleep":
                self.state = "idle"
        if self.state == "walk" and not self.dragging:
            geo = self.screen_geom()
            speed = 46.0
            x = self.x() + int(speed * self.walk_dir * dt)
            left = geo.left() - 30
            right = geo.right() - WINDOW_W + 30
            if x <= left:
                x = left
                self.walk_dir = 1
            elif x >= right:
                x = right
                self.walk_dir = -1
            self.move(x, self.y())
            if random.random() < dt * 0.35:
                self.set_state("idle", 1.0)
        if self.state == "eat" and random.random() < dt * 2.0:
            self.spawn("crumb", 1)

    def _update_particles(self, dt):
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vy += 14.0 * dt
            p.angle += p.spin
            alive.append(p)
        self.particles = alive

    def _update_blink(self, dt):
        if self.blinking:
            self.blink_timer -= dt
            if self.blink_timer <= 0:
                self.blinking = False
                self.blink_timer = random.uniform(1.8, 5.0)
        else:
            self.blink_timer -= dt
            if self.blink_timer <= 0:
                self.blinking = True
                self.blink_timer = 0.12

    def _update_bubble(self, dt):
        if self.bubble:
            self.bubble.life -= dt
            if self.bubble.life <= 0:
                self.bubble = None

    def _update_mood(self):
        h = self.data["happiness"]
        if self.state == "sleep":
            self.mood = "neutral"
        elif h >= 72:
            self.mood = "happy"
        elif h < 30:
            self.mood = "sad"
        else:
            self.mood = "neutral"

    def _sync_mask(self):
        """Only the pet (and its balloon/particles) accept mouse clicks.

        The mask doubles as the window region, so it must also cover every
        pixel we paint — otherwise the balloon and floating hearts get clipped
        away. Updates are throttled because setMask is a native call.
        """
        self._mask_tick += 1
        if self._mask_tick % 4:
            return
        region = pet_art.click_region(self.pet_rect())
        if self.bubble:
            region = region.united(QRegion(self._bubble_rect().toRect()))
        for particle in self.particles:
            r = QRectF(
                particle.x - particle.size,
                particle.y - particle.size,
                particle.size * 2,
                particle.size * 2,
            )
            region = region.united(QRegion(r.toRect()))
        if region != self._mask_region:
            self._mask_region = region
            self.setMask(region)

    # --------------------------------------------------------------- drawing
    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

            if self.bubble:
                self._draw_bubble(painter)

            pet_rect = self.pet_rect()
            pet_art.draw_cat(
                painter,
                pet_rect,
                self.t,
                self.state,
                self.blinking,
                self.mouse_look[0],
                self.mouse_look[1],
                self.mood,
                asleep=self.state == "sleep",
            )

            for particle in self.particles:
                self._draw_particle(painter, particle)
        except Exception:
            # never let a drawing error kill the app or leak painter state
            traceback.print_exc()
        finally:
            painter.end()

    def _bubble_rect(self):
        """Geometry of the speech balloon for the current message."""
        text = self.bubble.text if self.bubble else ""
        font = QFont("Segoe UI", 10)
        font.setBold(True)
        metrics = QFontMetrics(font)
        width = min(WINDOW_W - 8, metrics.horizontalAdvance(text) + 26)
        height = 32
        x = (WINDOW_W - width) / 2
        y = max(2.0, self.pet_rect().top() - height - 14)
        return QRectF(x, y, width, height)

    def _draw_bubble(self, painter):
        text = self.bubble.text
        rect = self._bubble_rect()
        x, y, width, height = rect.x(), rect.y(), rect.width(), rect.height()
        alpha = 1.0 if self.bubble.life > 0.5 else max(0.0, self.bubble.life / 0.5)

        body = QColor(255, 250, 240, int(245 * alpha))
        edge = QColor(120, 90, 60, int(220 * alpha))

        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y, width, height), 12, 12)
        tail = QPainterPath()
        tail.moveTo(WINDOW_W / 2 - 9, y + height - 1)
        tail.lineTo(WINDOW_W / 2 + 9, y + height - 1)
        tail.lineTo(WINDOW_W / 2, y + height + 12)
        tail.closeSubpath()
        path = path.united(tail)

        painter.setPen(QPen(edge, 2))
        painter.setBrush(body)
        painter.drawPath(path)
        font = QFont("Segoe UI", 10)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QPen(edge, 1.6))
        painter.drawText(rect, int(Qt.AlignmentFlag.AlignCenter), text)

    def _draw_particle(self, painter, particle):
        alpha = max(0.0, min(1.0, particle.life / particle.max_life))
        size = particle.size
        if particle.kind == "heart":
            self._draw_heart(painter, particle, size, alpha)
        elif particle.kind == "spark":
            self._draw_spark(painter, particle, size, alpha)
        else:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(200, 140, 70, int(230 * alpha)))
            painter.drawEllipse(QPointF(particle.x, particle.y), size * 0.28, size * 0.28)

    def _draw_heart(self, painter, particle, size, alpha):
        painter.save()
        painter.translate(particle.x, particle.y)
        painter.rotate(math.degrees(particle.angle))
        path = QPainterPath()
        path.moveTo(0, size * 0.45)
        path.cubicTo(-size * 0.75, -size * 0.05, -size * 0.38, -size * 0.62, 0, -size * 0.26)
        path.cubicTo(size * 0.38, -size * 0.62, size * 0.75, -size * 0.05, 0, size * 0.45)
        painter.setPen(QPen(QColor(120, 30, 40, int(200 * alpha)), 1.5))
        painter.setBrush(QColor(255, 90, 110, int(235 * alpha)))
        painter.drawPath(path)
        painter.restore()

    def _draw_spark(self, painter, particle, size, alpha):
        painter.save()
        painter.translate(particle.x, particle.y)
        painter.setPen(QPen(QColor(255, 200, 70, int(230 * alpha)), 2.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        path = QPainterPath()
        path.moveTo(0, -size * 0.5)
        path.lineTo(0, size * 0.5)
        path.moveTo(-size * 0.5, 0)
        path.lineTo(size * 0.5, 0)
        painter.drawPath(path)
        painter.restore()

    def closeEvent(self, event):
        save_state(self.data)
        log("pet closed")
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("VisualPet")
    app.setQuitOnLastWindowClosed(True)
    app.setWindowIcon(pet_art_icon())

    # Only one pet at a time: a second instance hands over and exits.
    if not claim_single_instance():
        log("another pet is already running; exiting")
        return 0

    pet = PetWindow()
    pet.show()
    log("pet started")
    sys.exit(app.exec())


def pet_art_icon():
    from PySide6.QtGui import QIcon, QPixmap

    pixmap = QPixmap(128, 128)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    pet_art.draw_head_icon(painter, 128)
    painter.end()
    return QIcon(pixmap)


if __name__ == "__main__":
    main()
