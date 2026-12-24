$ErrorActionPreference='Stop'
$env:TEMP=Join-Path $PSScriptRoot 'download_tmp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force|Out-Null
$folder=Join-Path $PSScriptRoot ('native_runtime\game-input-contract-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $folder | Out-Null
$stub=@'
using System;using System.Collections.Generic;
public static class WindowsAPI {public static bool own;public static bool IsOwnProcessWindow(IntPtr h){return own;}}
namespace GlobalHotkeys {
 public class Registration {public uint Vk=42;public string Trigger;}
 public class MessageThread {public object _regLock=new object();public Dictionary<int,Registration> _registrations=new Dictionary<int,Registration>{{1,new Registration{Trigger="KeyDown"}},{2,new Registration{Trigger="KeyUp"}}};}
 public static class GlobalHotkeys {public static MessageThread _messageThread=new MessageThread();}
}
public class InputData {public bool isPttKeyDown=true;}
public class InputPipe {public int releases;public void NotifyUserInputReleased(){releases++;}}
public class InputController {
 public InputData appData=new InputData();public InputPipe pipecatController=new InputPipe();public string pttState="HoldingPtt";public bool wasPTTDown=true,wasShowAreaDown=true;public int stops;
 public void StopSpeakingDelayed(){stops++;}public void ResetPttState(){pttState="Idle";}
}
'@
Add-Type -TypeDefinition $stub -OutputAssembly (Join-Path $folder 'Assembly-CSharp.dll')
Add-Type -Path (Join-Path $folder 'Assembly-CSharp.dll')
Add-Type -Path (Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Animates.LocalWindows.dll')
$checks=[ordered]@{}
$checks.protected_external_denied=-not [LocalDesktop]::InputAllowed($true,$false)
$checks.protected_own_allowed=[LocalDesktop]::InputAllowed($true,$true)
$checks.unprotected_external_allowed=[LocalDesktop]::InputAllowed($false,$false)
$checks.unprotected_own_allowed=[LocalDesktop]::InputAllowed($false,$true)
[WindowsAPI]::own=$false
$checks.external_hook_callback_blocked=-not [LocalDesktop]::AllowHotkey(1)
$checks.unmatched_release_blocked=-not [LocalDesktop]::AllowHotkey(2)
[WindowsAPI]::own=$true
$checks.own_press_allowed=[LocalDesktop]::AllowHotkey(1)
[WindowsAPI]::own=$false
$checks.accepted_press_releases_after_focus_changes=[LocalDesktop]::AllowHotkey(2)
$checks.release_only_once=-not [LocalDesktop]::AllowHotkey(2)
$c=New-Object InputController
$checks.background_poll_stopped=-not [LocalDesktop]::AllowPolling($c,$true)
$checks.pending_recording_released=($c.pipecatController.releases -eq 1 -and $c.stops -eq 1)
$checks.no_stale_ptt_state=($c.pttState -eq 'Idle' -and -not $c.wasPTTDown -and -not $c.appData.isPttKeyDown)
[void][LocalDesktop]::AllowPolling($c,$true)
$checks.no_repeated_release=($c.pipecatController.releases -eq 1)
$checks.background_screen_shortcut_blocked=(-not [LocalDesktop]::AllowPolling($c,$false)) -and -not $c.wasShowAreaDown
[WindowsAPI]::own=$true
$checks.own_poll_allowed=[LocalDesktop]::AllowPolling($c,$true)
$result=@{passed=($checks.Values -notcontains $false);checks=$checks;scope='isolated fake owning process/registrations; actual helper policy, no key injection or device changes'}
$result|ConvertTo-Json -Depth 5|Set-Content (Join-Path $folder 'results.json') -Encoding utf8
Set-Content (Join-Path $PSScriptRoot 'native_runtime\game-input-contract-path.txt') (Join-Path $folder 'results.json')
$result|ConvertTo-Json -Depth 5 -Compress
if(-not $result.passed){throw 'Game input contract failed'}
