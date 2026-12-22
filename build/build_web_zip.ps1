# Build a standalone "web" zip of the source (runs with Python + default browser, no .exe).
#
#   powershell -ExecutionPolicy Bypass -File build\build_web_zip.ps1
#
# Output: dist\LocalFileConverter-Web-1.2.0.zip

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $root

$ver = '1.2.0'
$stage = "build\_web_stage"
if (Test-Path $stage) { Remove-Item -Recurse -Force $stage }
New-Item -ItemType Directory -Force -Path "$stage\converter\engines" | Out-Null

$files = @(
    'app.py', 'server.py', 'paths.py', 'installer.py', 'requirements.txt',
    'run_web.bat', 'setup.ps1', 'install_libreoffice.ps1',
    'README.md', 'README.fa.md', 'LICENSE'
)
foreach ($f in $files) { Copy-Item $f "$stage\$f" -Force }

Copy-Item "converter\*.py" "$stage\converter\" -Force
Copy-Item "converter\engines\*.py" "$stage\converter\engines\" -Force
Copy-Item "web" "$stage\web" -Recurse -Force

New-Item -ItemType Directory -Force -Path "dist" | Out-Null
$zip = "dist\LocalFileConverter-Web-$ver.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }
Compress-Archive -Path "$stage\*" -DestinationPath $zip -CompressionLevel Optimal
Remove-Item -Recurse -Force $stage

Write-Host "Web zip created: $zip  ($([math]::Round((Get-Item $zip).Length / 1KB, 0)) KB)"
