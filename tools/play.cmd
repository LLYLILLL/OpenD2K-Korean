@echo off
setlocal EnableExtensions DisableDelayedExpansion
for %%R in ("%~dp0..") do set "ROOT=%%~fR"
set "MODE=launch"
if /i "%~1"=="--check" set "MODE=check"
"%ROOT%\.local\portable\python\python.exe" -B -X utf8 "%ROOT%\tools\portable.py" %MODE%
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" if /i not "%~1"=="--check" pause
exit /b %RC%
