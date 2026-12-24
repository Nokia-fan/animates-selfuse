# Compatibility entry point; settings now live inside the original application.
$ErrorActionPreference = 'Stop'
Write-Host 'Settings are inside Animates: right-click the character -> Settings -> bottom tabs.'
& (Join-Path $PSScriptRoot 'start_mod.ps1')
