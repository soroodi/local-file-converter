# Build the Windows installer with Inno Setup.
#
#   powershell -ExecutionPolicy Bypass -File build\build_installer.ps1
#
# Prerequisites:
#   - dist\LocalFileConverter\LocalFileConverter.exe  (run build\build_exe.ps1 first)
#   - ISCC.exe from Inno Setup 6, either in build_tools\InnoSetup or on PATH
#
# Output: dist\LocalFileConverter-Setup-1.0.0.exe

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

$appDir = "dist\LocalFileConverter"
if (-not (Test-Path "$appDir\LocalFileConverter.exe")) {
    throw "Build the executable first:  powershell -ExecutionPolicy Bypass -File build\build_exe.ps1"
}

# Bundle FFmpeg (only ffmpeg.exe is needed at runtime) so audio/video works out of the box.
$ff = "tools\ffmpeg\bin\ffmpeg.exe"
if (Test-Path $ff) {
    $dst = "$appDir\tools\ffmpeg\bin"
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item $ff "$dst\ffmpeg.exe" -Force
    Write-Host "Bundled FFmpeg into $dst"
} else {
    Write-Warning "tools\ffmpeg\bin\ffmpeg.exe not found - the installer will not include FFmpeg."
}

$iscc = "build_tools\InnoSetup\ISCC.exe"
if (-not (Test-Path $iscc)) {
    $cmd = Get-Command iscc -ErrorAction SilentlyContinue
    if ($cmd) { $iscc = $cmd.Source }
}
if (-not (Test-Path $iscc)) {
    throw "ISCC.exe not found. Install Inno Setup 6 or place it in build_tools\InnoSetup."
}

& $iscc "build\installer.iss"
if ($LASTEXITCODE -ne 0) { throw "ISCC failed with exit code $LASTEXITCODE" }

$setup = Get-ChildItem "dist\LocalFileConverter-Setup-*.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Write-Host ""
Write-Host "Installer created: $($setup.FullName)  ($([math]::Round($setup.Length / 1MB, 1)) MB)"
