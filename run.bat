@echo off
rem ---- Local File Converter launcher ----
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
  py app.py %*
) else (
  python app.py %*
)

echo.
echo Server stopped.
pause
