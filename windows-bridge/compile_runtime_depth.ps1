$ErrorActionPreference='Stop'
$env:TEMP=Join-Path $PSScriptRoot 'download_tmp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force|Out-Null
if($PSVersionTable.PSEdition -eq 'Core'){throw 'Requires Windows PowerShell 5'}
$backup=Join-Path $PSScriptRoot 'runtime-depth-backup-20261113-162744'
$build=Join-Path $backup ('netfx-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $build | Out-Null
$target=Join-Path $build 'Animates.LocalWindows.dll'
$managed=Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed'
Add-Type -Path @((Join-Path $PSScriptRoot 'native-settings\LocalWindowActions.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalRuntime.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalActivity.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalWardrobe.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalDesktop.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalVoiceDock.cs')) -OutputAssembly $target -OutputType Library
Copy-Item -LiteralPath $target -Destination (Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Animates.LocalWindows.dll') -Force
Write-Output 'Compiled and deployed .NET Framework native helper.'
