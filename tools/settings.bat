@echo off
rem Versora settings for Windows: double-click. Saves theme, resolution, menu mode, language, keyboard and timeout for EVERY next boot.
rem It finds the Ventoy USB by itself. Optional: settings.bat E:\ --theme clay
setlocal
where python >nul 2>nul && (python "%~dp0versora.py" settings %* & goto done)
where py >nul 2>nul && (py -3 "%~dp0versora.py" settings %* & goto done)
echo Python 3 was not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH").
:done
pause
