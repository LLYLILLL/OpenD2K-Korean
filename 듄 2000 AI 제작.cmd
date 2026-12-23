@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PY=%~dp0.local\portable\python\python.exe"
if not exist "%PY%" set "PY=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
set "ACTION="
if /i "%~1"=="--check" set "ACTION=--check"
if exist "%PY%" (
  "%PY%" -B -X utf8 "%~dp0tools\create_session.py" %ACTION%
) else (
  py -3 -B -X utf8 "%~dp0tools\create_session.py" %ACTION%
)
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" if not defined ACTION pause
exit /b %RC%
