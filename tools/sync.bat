@echo off
rem Versora sync for Windows: double-click, type the drive letter of the Ventoy USB (for example E).
setlocal
set /p DRV=Drive letter of the Ventoy USB (for example E): 
if "%DRV%"=="" goto :eof
python "%~dp0versora.py" sync %DRV%:\
if errorlevel 1 python3 "%~dp0versora.py" sync %DRV%:\
pause
