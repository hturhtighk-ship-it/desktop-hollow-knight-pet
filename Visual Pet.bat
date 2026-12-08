@echo off
rem Launch the Knight desktop companion (silent, no console window).
setlocal
set "APPDIR=%~dp0"
if exist "%APPDIR%.venv\Scripts\pythonw.exe" (
    start "" "%APPDIR%.venv\Scripts\pythonw.exe" "%APPDIR%main.py"
) else (
    start "" pythonw "%APPDIR%main.py"
)
endlocal
