# Install LibreOffice locally WITHOUT administrator rights.
#
# Downloads the official LibreOffice MSI and performs an "administrative
# install" (msiexec /a) which simply extracts all files into ./tools/libreoffice.
# The conversion engine auto-detects tools\libreoffice\program\soffice.exe.
#
#   powershell -ExecutionPolicy Bypass -File install_libreoffice.ps1

$ErrorActionPreference = 'Stop'
$root  = Split-Path -Parent $MyInvocation.MyCommand.Path
$tools = Join-Path $root 'tools'
New-Item -ItemType Directory -Force -Path $tools | Out-Null

$version = '26.8.3'
$url = "https://download.documentfoundation.org/libreoffice/stable/$version/win/x86_64/LibreOffice_${version}_Win_x86-64.msi"
$msi = Join-Path $tools 'libreoffice.msi'
$dest = Join-Path $tools 'libreoffice'
$soffice = Join-Path $dest 'program\soffice.exe'

if (Test-Path $soffice) {
    Write-Host "LibreOffice is already present at tools\libreoffice"
    exit 0
}

if (-not (Test-Path $msi)) {
    Write-Host "Downloading LibreOffice $version (~360 MB) ..."
    & curl.exe -L --retry 3 -o $msi $url
    if ($LASTEXITCODE -ne 0) { throw "Download failed" }
}

Write-Host "Extracting (no admin rights required) ..."
$layout = Join-Path $tools 'lo_layout'
if (Test-Path $layout) { Remove-Item -Recurse -Force $layout }
$proc = Start-Process -FilePath 'msiexec.exe' `
    -ArgumentList @('/a', "`"$msi`"", '/qn', "TARGETDIR=`"$layout`"") `
    -Wait -PassThru
if ($proc.ExitCode -ne 0) {
    throw "msiexec failed with exit code $($proc.ExitCode)"
}

$found = Get-ChildItem $layout -Recurse -Filter soffice.exe -ErrorAction SilentlyContinue |
         Select-Object -First 1
if (-not $found) { throw "soffice.exe not found after extraction" }

$program = Split-Path $found.FullName -Parent       # ...\LibreOffice\program
$loRoot  = Split-Path $program -Parent              # ...\LibreOffice
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
Move-Item $loRoot $dest
Remove-Item -Recurse -Force $layout -ErrorAction SilentlyContinue

if (Test-Path $soffice) {
    Write-Host ""
    Write-Host "LibreOffice ready at: $dest"
    Write-Host "Restart the converter app to enable the Office engine."
} else {
    throw "Extraction finished but soffice.exe is missing"
}