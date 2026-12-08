"""Verify the autostart registry toggle round-trips correctly."""

import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJ))

import pet_state

print("enabled before:", pet_state.autostart_enabled())
pet_state.set_autostart(True)
print("after enabling :", pet_state.autostart_enabled())
pet_state.set_autostart(False)
print("after disabling:", pet_state.autostart_enabled())
pet_state.set_autostart(True)
print("restored       :", pet_state.autostart_enabled())

# show the stored command so it can be eyeballed
import winreg
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, pet_state.RUN_KEY)
try:
    value, _ = winreg.QueryValueEx(key, pet_state.APP_NAME)
    print("stored command:", value)
finally:
    winreg.CloseKey(key)
