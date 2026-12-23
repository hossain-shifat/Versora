@echo off
rem Double-click: sorts ISO and Tools into folders, writes the menu names, turns AutoSync on.
cd /d "%~dp0"
set "PY="
py -3 -c "" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "" >nul 2>&1 && set "PY=python"
if not defined PY goto nopython
%PY% "%~dp0ventoy\versora-tools\versora.py" sync "%~dp0."
if errorlevel 1 goto failed
%PY% "%~dp0ventoy\versora-tools\versora.py" autostart on
if errorlevel 1 goto failed
echo.
echo DONE. Safely eject the USB, then boot from it.
pause
exit /b 0
:nopython
echo Python 3 is not installed. Get it from https://www.python.org/downloads/
echo Tick "Add python.exe to PATH" while installing, then double-click this file again.
pause
exit /b 1
:failed
echo.
echo FAILED. Copy the text above and send it to the developer.
pause
exit /b 1
