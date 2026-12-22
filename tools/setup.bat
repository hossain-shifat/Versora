@echo off
rem Versora SETUP for Windows: double-click this once. It turns on AutoSync (sorting + names by itself).
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0autosync-install.ps1"
if errorlevel 1 echo Setup did not finish, read the message above.
pause
