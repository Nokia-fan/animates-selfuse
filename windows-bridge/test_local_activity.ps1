$ErrorActionPreference='Stop'
$env:TEMP=Join-Path $PSScriptRoot 'download_tmp';$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force|Out-Null
# Isolated state-controller contract test; never loads the live client or sends input.
$folder=Join-Path $PSScriptRoot ('native_runtime\activity-test-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $folder -Force|Out-Null
$stub=@'
using System.Collections.Generic;
public class AnimatorStatesController {
 public static bool HasBoolParam(States d,string id){return d.available.Contains(id);}
 public static void ActivateAnimatorParameter(States d,string id){d.activeBoolParams.Add(id);}
 public static void DeactivateAnimatorParameter(States d,string id){d.activeBoolParams.Remove(id);}
}
public class States {public HashSet<string> activeBoolParams=new HashSet<string>();public HashSet<string> available=new HashSet<string>{"phone","typing"};}
public class Animation {public States animatorStatesData=new States();}
public class Character {public Animation animationData=new Animation();public bool isSpeaking;}
public class Scene {public Character characterData=new Character();}
public class Mic {public bool continuousMicMuted;}
public class App {public Scene sceneData=new Scene();public Mic micData=new Mic();}
public class Pipecat {public bool IsConnected{get;set;}public bool ContinuousMode{get;set;}public object ws=new object();public List<string> signals=new List<string>();private bool TrySendTextEvent(string s){signals.Add(s);return true;}}
public class Controller {public App appData=new App();public Pipecat pipecatController=new Pipecat();}
public class Electron {public string mode="";public void SendShowInput(string value){mode=value;}}
'@
$stubPath=Join-Path $folder 'AnimatorStates.dll'
Add-Type -TypeDefinition $stub -OutputAssembly $stubPath
Add-Type -Path $stubPath
[Reflection.Assembly]::LoadFrom($stubPath)|Out-Null
$source=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'native-settings\LocalActivity.cs'))
$source=$source.Replace('catch { /* Character destruction/loading must not interrupt the original loop. */ }','catch { throw; }')
$source+="`npublic static class LocalVoiceDock {public static bool EndInput(){return LocalActivity.Continuous;} }"
$source+="`npublic static class LocalRuntime {public static void ActivityEvent(string s,string p){} }"
$source+=@'

public static class ActivityTestResolver {public static void Install(){AppDomain.CurrentDomain.AssemblyResolve += (s,e) => e.Name.Split(',')[0]=="AnimatorStates" ? typeof(AnimatorStatesController).Assembly : null;}}
'@
Add-Type -TypeDefinition $source -ReferencedAssemblies @('System.dll',$stubPath)
[ActivityTestResolver]::Install()
$c=[Controller]::new()
$checks=[ordered]@{}
$c.pipecatController.IsConnected=$true;$c.pipecatController.ContinuousMode=$true
[LocalActivity]::SyncContinuous($c);[LocalActivity]::SyncContinuous($c)
$checks.continuous_start_once=($c.pipecatController.signals.Count -eq 1 -and $c.pipecatController.signals[0] -eq 'local.continuous.start')
$c.appData.micData.continuousMicMuted=$true;[LocalActivity]::SyncContinuous($c)
$checks.continuous_mute=($c.pipecatController.signals[1] -eq 'local.continuous.mute')
$c.pipecatController.ws=New-Object object;[LocalActivity]::SyncContinuous($c)
$checks.continuous_reconnect_replays=($c.pipecatController.signals.Count -eq 3)
$c.pipecatController.ContinuousMode=$false;[LocalActivity]::SyncContinuous($c)
$checks.continuous_stop=($c.pipecatController.signals[3] -eq 'local.continuous.stop')
$electron=[Electron]::new();[LocalActivity]::EndInput($electron)
$checks.ptt_keeps_text_surface=($electron.mode -eq 'text')
[LocalActivity]::Typing($true);[LocalActivity]::Tick($c,$true)
$checks.typing_visible_parameter=([LocalActivity]::State -eq 'listening' -and [LocalActivity]::Parameter -eq 'phone')
[LocalActivity]::Message('{"type":"local.activity","data":{"state":"thinking"}}')
[LocalActivity]::Message('{"type":"local.typing","data":{"active":false}}')
[LocalActivity]::Tick($c,$true)
$checks.typing_stop_preserves_wait=([LocalActivity]::State -eq 'thinking' -and [LocalActivity]::Parameter -eq 'phone')
$c.appData.sceneData.characterData.animationData.animatorStatesData.activeBoolParams.Clear()
Start-Sleep -Milliseconds 300
[LocalActivity]::Tick($c,$true)
$checks.original_reset_recovered=$c.appData.sceneData.characterData.animationData.animatorStatesData.activeBoolParams.Contains('phone')
$c.appData.sceneData.characterData.isSpeaking=$true
[LocalActivity]::Message('{"type":"local.activity","data":{"state":"speaking"}}');[LocalActivity]::Tick($c,$true)
$checks.speech_releases_busy=([LocalActivity]::Parameter -eq '')
$c.appData.sceneData.characterData.isSpeaking=$false
[LocalActivity]::Message('{"type":"local.activity","data":{"state":"idle"}}')
Start-Sleep -Milliseconds 1550
[LocalActivity]::Tick($c,$true)
$checks.finished_idle=([LocalActivity]::State -eq 'idle' -and [LocalActivity]::Parameter -eq '')
$c.pipecatController.ContinuousMode=$true;[LocalActivity]::SyncContinuous($c)
[LocalActivity]::Voice($true);[LocalActivity]::Tick($c,$true)
$checks.continuous_listening_never_phone=([LocalActivity]::State -eq 'listening' -and [LocalActivity]::Parameter -eq '' -and -not $c.appData.sceneData.characterData.animationData.animatorStatesData.activeBoolParams.Contains('phone'))
[LocalActivity]::Voice($false);[LocalActivity]::Message('{"type":"local.activity","data":{"state":"thinking"}}');[LocalActivity]::Tick($c,$true)
$checks.continuous_wait_never_phone=([LocalActivity]::State -eq 'thinking' -and [LocalActivity]::Parameter -eq '')
[LocalActivity]::EndInput($electron);$checks.continuous_does_not_auto_reopen_panel=($electron.mode -eq 'text')
$c.appData.sceneData.characterData.animationData.animatorStatesData.available.Add('listening')|Out-Null
[LocalActivity]::Tick($c,$true);$checks.reuses_existing_listening=([LocalActivity]::Parameter -eq 'listening')
$c.appData.sceneData.characterData.animationData.animatorStatesData.available.Remove('listening')|Out-Null
$c.pipecatController.ContinuousMode=$false;[LocalActivity]::SyncContinuous($c);[LocalActivity]::Tick($c,$true)
$checks.text_wait_phone_retained=([LocalActivity]::Parameter -eq 'phone')
$checks|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $folder 'activity-contract.json') -Encoding utf8
if($checks.Values -contains $false){throw 'Activity contract failed'}
$checks|ConvertTo-Json

Set-Content -LiteralPath (Join-Path $PSScriptRoot 'native_runtime\voice-ui-contract-path.txt') -Value (Join-Path $folder 'activity-contract.json')
