$ErrorActionPreference='Stop'
# Isolated managed policy checks. Fake handles are never passed to Win32.
$folder=Join-Path $PSScriptRoot ('native_runtime\desktop-contract-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $folder | Out-Null
$stub=@'
using System;
public static class WindowsAPI {
 public static bool covers,own,topmost=true;public static int changes;
 public static IntPtr MainHwnd {get{return new IntPtr(9);}}
 public static bool IsOwnProcessWindow(IntPtr value){return own;}
 public static bool CoversItsMonitor(IntPtr value){return covers;}
 public static bool HasTopmostStyle(IntPtr value){return topmost;}
 public static void SetAlwaysOnTop(IntPtr value,bool enabled){topmost=enabled;changes++;}
}
public class DesktopData {public string uiMode="Compact";}
public class DesktopController {public DesktopData appData=new DesktopData();}
'@
Add-Type -TypeDefinition $stub -OutputAssembly (Join-Path $folder 'Assembly-CSharp.dll')
Add-Type -Path (Join-Path $folder 'Assembly-CSharp.dll')
Add-Type -Path (Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Animates.LocalWindows.dll')
$controller=New-Object DesktopController
$checks=[ordered]@{}
[WindowsAPI]::covers=$true
[LocalDesktop]::ForegroundChanged($controller,[IntPtr]11)
$checks.fullscreen_external_yields_topmost=-not [WindowsAPI]::topmost
$count=[WindowsAPI]::changes
[LocalDesktop]::ForegroundChanged($controller,[IntPtr]11)
$checks.repeated_fullscreen_does_not_repin=([WindowsAPI]::changes -eq ($count+1)) -and -not [WindowsAPI]::topmost
[WindowsAPI]::covers=$false
[LocalDesktop]::ForegroundChanged($controller,[IntPtr]11)
$checks.normal_desktop_restores_previous_topmost=[WindowsAPI]::topmost
[WindowsAPI]::own=$true;[WindowsAPI]::covers=$true;$count=[WindowsAPI]::changes
[LocalDesktop]::ForegroundChanged($controller,[IntPtr]11)
$checks.own_windows_do_not_trigger_game_policy=([WindowsAPI]::changes -eq $count)
[WindowsAPI]::own=$false;$controller.appData.uiMode='FullScreen'
[LocalDesktop]::ForegroundChanged($controller,[IntPtr]11)
$checks.fullscreen_companion_view_not_treated_as_desktop=([WindowsAPI]::changes -eq $count)
$checks.zero_handle_focus_fails_without_injection=(-not [LocalDesktop]::SafeActivate([IntPtr]::Zero))
$checks|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $folder 'results.json') -Encoding utf8
Set-Content -LiteralPath (Join-Path $PSScriptRoot 'native_runtime\desktop-contract-path.txt') -Value (Join-Path $folder 'results.json')
$checks|ConvertTo-Json -Compress
if($checks.Values -contains $false){throw 'Desktop policy contract failed'}
