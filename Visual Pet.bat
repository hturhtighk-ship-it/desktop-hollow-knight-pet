@echo off
rem Launch Visual Pet (silent, no console window).
setlocal
set "APPDIR=%~dp0"
if exist "%APPDIR%.venv\Scripts\pythonw.exe" (
    start "" "%APPDIR%.venv\Scripts\pythonw.exe" "%APPDIR%main.py"
) else (
    start "" pythonw "%APPDIR%main.py"
)
endlocal
