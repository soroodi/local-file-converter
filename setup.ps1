# Local File Converter — setup script (Windows / PowerShell)
#
#   powershell -ExecutionPolicy Bypass -File setup.ps1
#
# Optional flags:
#   -InstallLibreOffice   try to install LibreOffice via winget (enables the
#                         document/office conversion engine)

param(
    [switch]$InstallLibreOffice
)

$ErrorActionPreference = 'Stop'
$root  = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$tools = Join-Path $root 'tools'
New-Item -ItemType Directory -Force -Path $tools | Out-Null

Write-Host ""
Write-Host "============================================"
Write-Host "  Local File Converter - setup"
Write-Host "============================================"

# ---------------------------------------------------------------- Python deps
Write-Host ""
Write-Host "[1/3] Installing Python dependencies..."
$py = (Get-Command py -ErrorAction SilentlyContinue)
if ($py) { & py -m pip install --upgrade --disable-pip-version-check -r requirements.txt }
else      { & python -m pip install --upgrade --disable-pip-version-check -r requirements.txt }

# -------------------------------------------------------------------- FFmpeg
Write-Host ""
Write-Host "[2/3] Checking FFmpeg..."
$ffdir = Join-Path $tools 'ffmpeg'
$ffexe = Join-Path $ffdir 'bin\ffmpeg.exe'
if (Test-Path $ffexe) {
    Write-Host "  FFmpeg already present."
}
else {
    $zip = Join-Path $tools 'ffmpeg.zip'
    if (-not (Test-Path $zip)) {
        Write-Host "  Downloading FFmpeg (~90 MB)..."
        & curl.exe -L --retry 3 -o $zip `
          'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip'
    }
    Write-Host "  Extracting FFmpeg..."
    $tmp = Join-Path $tools 'ffmpeg_tmp'
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    $inner = (Get-ChildItem $tmp -Directory | Select-Object -First 1)
    if (Test-Path $ffdir) { Remove-Item -Recurse -Force $ffdir }
    Move-Item $inner.FullName $ffdir
    Remove-Item -Recurse -Force $tmp
    Write-Host "  FFmpeg installed into tools\ffmpeg"
}

# -------------------------------------------------------------- LibreOffice
Write-Host ""
Write-Host "[3/3] LibreOffice (optional)..."
$soffice = Get-Command soffice -ErrorAction SilentlyContinue
if (-not $soffice) {
    $soffice = Test-Path 'C:\Program Files\LibreOffice\program\soffice.exe'
}
if ($soffice) {
    Write-Host "  LibreOffice detected - office conversions enabled."
}
elseif ($InstallLibreOffice) {
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Host "  Installing LibreOffice via winget (this may take a while)..."
        & winget install --id TheDocumentFoundation.LibreOffice -e --accept-source-agreements --accept-package-agreements
    }
    else {
        Write-Host "  winget not found. Please install LibreOffice manually from:"
        Write-Host "  https://www.libreoffice.org/download/download/"
    }
}
else {
    Write-Host "  Skipped. Office <-> PDF/DOCX conversions need LibreOffice."
    Write-Host "  Re-run with:  setup.ps1 -InstallLibreOffice"
}

Write-Host ""
Write-Host "Setup complete. Launch the app with:  run.bat   (or  python app.py)"
Write-Host ""
