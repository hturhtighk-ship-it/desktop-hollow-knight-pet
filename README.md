# Visual Pet

A desktop companion that lives on top of your Windows desktop.

`Mimi` is a small cream cat drawn entirely as vectors — no image files — so she
stays crisp at any screen scale. She wanders along the bottom of your screen,
gets hungry, sleepy and bored on her own, and reacts when you interact with her.

## Running it

**Desktop shortcut** — `Visual Pet.lnk` on your Desktop starts her.

From a terminal:

    .venv\Scripts\python.exe main.py

She is also registered to start automatically when you log in
(`HKCU\...\Run\VisualPet`), which you can toggle from her right-click menu.

## Interacting

| Action | Result |
| --- | --- |
| Left-drag | Move her anywhere on screen |
| Double-click | Pet her — hearts float up, happiness rises |
| Right-click | Menu: Feed, Play, Pet, Sleep/Wake, Stats, Rename, Start with Windows, Reset, Quit |

Her right-click menu is the full control panel.

## Stats

| Stat | Drains | Restored by |
| --- | --- | --- |
| 🍎 Fullness | always | Feed |
| 💛 Happiness | always | Pet / Play |
| ⚡ Energy | while awake | Sleep |

When she gets hungry she asks for food; when she runs low on energy she curls
up and naps until she is rested.

## Where things live

- `%USERPROFILE%\.visualpet\pet_state.json` — saved stats and position
- `%USERPROFILE%\.visualpet\pet.log` — startup and error log
- `.venv\` — Python environment with PySide6 and Pillow

The save file lives in the user profile rather than `%APPDATA%` because the
Microsoft Store build of Python virtualises `%APPDATA%` into a per-package
sandbox that Windows cleanup can wipe.

## Source layout

- `main.py` — window, behaviour loop, interactions
- `pet_art.py` — the cat, drawn with QPainter, plus the click region
- `pet_state.py` — persistence, autostart registration, logging

## Development helpers

    .venv\Scripts\python.exe test_draw.py          # exercise every draw path
    .venv\Scripts\python.exe render_preview.py     # sprite sheet -> preview.png
    .venv\Scripts\python.exe render_showcase.py    # all states -> pet_showcase.png
    .venv\Scripts\python.exe make_icon.py          # -> pet.ico
    .venv\Scripts\python.exe make_shortcut.py      # (re)create the Desktop shortcut
    .venv\Scripts\python.exe launch_pet.py         # start detached from the shell

`fetch_wheels.ps1` downloads the PySide6 wheels directly from a mirror; the
default PyPI CDN was throttled to a few KB/s on this machine.
