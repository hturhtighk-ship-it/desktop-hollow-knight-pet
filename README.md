# Hollow Knight Desktop Pet

A tiny masked bug-knight companion that wanders on top of your Windows desktop.

The Knight is drawn with crisp QPainter vector artwork: a pale mask, curved
horns, a layered indigo cloak and a small nail. Its animation clock advances
through **24 distinct frames per second**, while the transparent desktop
window remains responsive to mouse input.

## Running it

The existing Desktop shortcut named **Visual Pet.lnk** starts the companion.
After updating an existing installation, run `make_shortcut.py` once to
regenerate the Knight icon and refresh the shortcut.

From a terminal:

    .venv/Scripts/python.exe main.py

The existing Windows startup registration is preserved for upgrades
(HKCU / Run / VisualPet); it can be toggled from the Knight's right-click menu.

## Interacting

| Action | Result |
| --- | --- |
| Left-drag | Move the Knight anywhere on screen |
| Double-click | Greet the Knight; lavender sparks appear |
| Right-click | Gather Soul, explore, greet, rest at a bench, show stats, rename, toggle startup, reset, or quit |

The Knight can wander, occasionally run, look curious, react with sparkles,
gather a glowing Soul orb, and rest until its energy recovers.

## Stats

| Stat | Changes over time | Restored by |
| --- | --- | --- |
| Soul reserve | Slowly drains | Gather Soul |
| Bond | Slowly drains | Explore / Greet |
| Energy | Drains while awake | Rest at bench |

Legacy save-file field names are retained so existing installations keep
their saved position and progress. The old default name Mimi is migrated to
The Knight automatically.

## Where things live

- %USERPROFILE%/.visualpet/pet_state.json — saved stats and position
- %USERPROFILE%/.visualpet/pet.log — startup and error log
- .venv/ — Python environment with PySide6 and Pillow

## Source layout

- main.py — transparent window, behaviour loop and interactions
- pet_art.py — masked bug-knight vector artwork, 24 FPS frame clock and click region
- pet_state.py — persistence, autostart registration and logging

## Development helpers

    .venv/Scripts/python.exe test_draw.py          # exercise every animation state
    .venv/Scripts/python.exe render_preview.py     # render an animation contact sheet
    .venv/Scripts/python.exe render_showcase.py    # render the Knight in several states
    .venv/Scripts/python.exe make_icon.py          # regenerate pet.ico
    .venv/Scripts/python.exe make_shortcut.py      # recreate the Desktop shortcut
    .venv/Scripts/python.exe launch_pet.py         # start detached from the shell

