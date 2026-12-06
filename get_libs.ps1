$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$libs = Join-Path $PSScriptRoot "libs"
New-Item -ItemType Directory -Force -Path $libs | Out-Null

$zip = Join-Path $env:TEMP "LibreHardwareMonitor.zip"
$tmp = Join-Path $env:TEMP "LibreHardwareMonitor_extract"
$url = "https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases/latest/download/LibreHardwareMonitor.zip"

Invoke-WebRequest -Uri $url -OutFile $zip
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
Expand-Archive -Path $zip -DestinationPath $tmp -Force

Get-ChildItem -Path $tmp -Recurse -Filter *.dll | ForEach-Object {
    Copy-Item $_.FullName $libs -Force
}
Get-ChildItem -Path $libs -Filter *.dll | Unblock-File

if (-not (Test-Path (Join-Path $libs "LibreHardwareMonitorLib.dll"))) {
    throw "LibreHardwareMonitorLib.dll was not found in the download."
}
Write-Host "LibreHardwareMonitor files are ready in the libs folder."
