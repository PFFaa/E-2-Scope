@echo off
setlocal
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0firmware\flash.ps1" %*
set "rc=%errorlevel%"
if not "%rc%"=="0" echo Operation stopped. Read the reason above.
if "%~1"=="" pause
exit /b %rc%
