@echo off
setlocal EnableExtensions
rem ---- Local File Converter: run as a local web app (browser mode) ----
rem Works from the project root or from the installed app folder (web\app.py).
rem No .exe is launched, so Windows SmartScreen does not get in the way.

cd /d "%~dp0"
if not exist "app.py" if exist "web\app.py" cd /d "%~dp0web"

where py >nul 2>nul
if %errorlevel%==0 (
  set "PY=py -3"
) else (
  set "PY=python"
)

%PY% --version >nul 2>nul
if errorlevel 1 (
  echo.
  echo Python 3.11 or newer is required for the web version.
  echo Download it from: https://www.python.org/downloads/
  echo.
  pause
  exit /b 1
)

%PY% -c "import PIL, pypdf, fitz, reportlab, openpyxl, yaml, bs4, lxml, markdown, xmltodict, fontTools, svglib, py7zr, tomli_w, chardet, brotli" >nul 2>nul
if errorlevel 1 (
  echo Installing Python dependencies ^(first run only^)...
  %PY% -m pip install --disable-pip-version-check -r requirements.txt
  if errorlevel 1 (
    echo Failed to install dependencies. Check your internet connection.
    pause
    exit /b 1
  )
)

echo Starting Local File Converter in your default browser...
echo Close this window to stop the server.
%PY% app.py %*
pause
