@echo off
setlocal
rem Run in a Visual Studio x64 Native Tools Command Prompt
where cl >nul 2>nul || (echo Open the x64 Native Tools Command Prompt first. & exit /b 1)
set "scopeBuild=%TEMP%\e2scope-dsp-%RANDOM%-%RANDOM%"
mkdir "%scopeBuild%" || exit /b 1
pushd "%scopeBuild%" || exit /b 1
cl /nologo /O2 /std:c11 /LD "%~dp0..\firmware\dsp.c" /link /EXPORT:scope_analyze /OUT:scope_dsp.dll || (popd & exit /b 1)
python "%~dp0check_dsp.py" "%scopeBuild%\scope_dsp.dll"
set "scopeExit=%ERRORLEVEL%"
popd
exit /b %scopeExit%
