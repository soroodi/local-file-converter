# Build LocalFileConverter.exe with PyInstaller (one-folder distribution).
#
#   powershell -ExecutionPolicy Bypass -File build\build_exe.ps1
#
# Output: dist\LocalFileConverter\LocalFileConverter.exe
# Then run build\build_installer.ps1 to create the installer.

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

if (-not (Test-Path "assets\icon.ico")) {
    python "build\make_icon.py"
}

python -m PyInstaller --noconfirm --clean --windowed `
    --workpath "build\_pyinstaller" `
    --specpath "build" `
    --name LocalFileConverter `
    --icon "$root\assets\icon.ico" `
    --add-data "$root\web;web" `
    --collect-all pymupdf `
    --collect-all reportlab `
    --collect-all svglib `
    --collect-all fontTools `
    --collect-all py7zr `
    --collect-all markdown `
    --collect-all bs4 `
    --collect-all xmltodict `
    --collect-all yaml `
    --collect-all openpyxl `
    --collect-all pypdf `
    --hidden-import chardet `
    --hidden-import tomli_w `
    --hidden-import brotli `
    app.py

if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed (exit code $LASTEXITCODE)" }

if (-not (Test-Path "dist\LocalFileConverter\LocalFileConverter.exe")) {
    throw "Build failed: dist\LocalFileConverter\LocalFileConverter.exe not found"
}
Write-Host ""
Write-Host "Built: dist\LocalFileConverter\LocalFileConverter.exe"
