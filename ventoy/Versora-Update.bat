@echo off
rem Double-click: sorts and renames ISOs, writes menu names and USB stats, turns AutoSync on.
rem Works from the USB root or from inside the ventoy folder.
cd /d "%~dp0"
set "ROOT=%~dp0."
if exist "%~dp0versora-tools\versora.py" set "ROOT=%~dp0.."
set "APP=%ROOT%\ventoy\versora-tools\versora.py"
set "LOG=%ROOT%\ventoy\versora-update.log"
set "PYTHONIOENCODING=utf-8"
set "PY="
py -3 -c "" >nul 2>&1 && set "PY=py -3"
if not defined PY python -c "" >nul 2>&1 && set "PY=python"
if not defined PY goto nopython
rem Pillow draws the ring arcs on the USED / FREE / TOTAL cards
%PY% -c "import PIL" >nul 2>&1 || %PY% -m pip install --user pillow
%PY% "%APP%" sync "%ROOT%" > "%LOG%" 2>&1
set "RC=%errorlevel%"
type "%LOG%"
if not "%RC%"=="0" goto failed
set "THEME="
set /p "THEME=Theme at boot (fusion midnight graphite verdant clay liquid, Enter = keep): "
if defined THEME %PY% "%APP%" settings "%ROOT%" --theme %THEME%
%PY% "%APP%" autostart on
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
echo FAILED. Send the text above, or the file ventoy\versora-update.log
pause
exit /b 1
