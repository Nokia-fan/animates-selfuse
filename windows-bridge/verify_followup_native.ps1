$ErrorActionPreference='Stop'
if($PSVersionTable.PSEdition -eq 'Core'){throw 'Requires Windows PowerShell 5'}
Add-Type -Path (Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Animates.LocalWindows.dll')
Add-Type -TypeDefinition @'
public class FollowupProbePipecat {
 public string currentSpeakingId="resp_expected";
 public int interruptions;
 public void MakeSureCharacterInterrupted(){interruptions++;}
}
public class FollowupProbeController {
 public object pipecatController;
}
'@
$pipecat=New-Object FollowupProbePipecat
$controller=New-Object FollowupProbeController
$controller.pipecatController=$pipecat
[LocalActivity]::Message('{"type":"local.followup.cancel","data":{"id":"resp_expected"}}')
[LocalActivity]::Tick($controller,$true)
if($pipecat.interruptions -ne 1){throw 'Matching proactive audio was not interrupted.'}
[LocalActivity]::Message('{"type":"local.followup.cancel","data":{"id":"resp_other"}}')
[LocalActivity]::Tick($controller,$true)
if($pipecat.interruptions -ne 1){throw 'Unrelated response was interrupted.'}
[LocalActivity]::Message('{"type":"local.followup.cancel","data":{"id":"resp_expected"}}')
$pipecat.currentSpeakingId='resp_new_user_reply'
[LocalActivity]::Tick($controller,$true)
if($pipecat.interruptions -ne 1){throw 'New user reply was interrupted by stale cancel.'}
Write-Output '{"matching_cancel":true,"unrelated_untouched":true,"stale_cancel_untouched":true,"scope":"isolated reflection contract, not real speaker playback"}'
