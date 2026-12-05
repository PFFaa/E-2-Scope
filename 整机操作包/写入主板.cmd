@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0firmware\flash.ps1"
if errorlevel 1 echo Programming failed. Keep this window open to read the reason.
pause
