@echo off
rem Versora sync for Windows: double-click. Sorts ISO and Tools into folders, cleans the names, writes drive stats.
rem It finds the Ventoy USB by itself. Optional: sync.bat E:\
setlocal
where python >nul 2>nul && (python "%~dp0versora.py" sync %* & goto done)
where py >nul 2>nul && (py -3 "%~dp0versora.py" sync %* & goto done)
echo Python 3 was not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH").
:done
pause
