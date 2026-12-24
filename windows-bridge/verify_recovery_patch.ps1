$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
$managed=Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed'
$assembly=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path $managed 'Assembly-CSharp.dll'))
$perf=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path $managed 'Performance.Runtime.dll'))
try {
    $checks=[ordered]@{}
    foreach($entry in @(@('SceneLoader','Awake','LocalRuntime::Bootstrap'),@('WindowsUIController','UpdateData','LocalRuntime::Tick'),@('UI.WebUI.WebUIWindowManager','HandleChannel','LocalWindowActions::Handle'))) {
        $body=$assembly.Find($entry[0],$true).FindMethod($entry[1]).Body
        $checks[($entry[0]+'.'+$entry[1])]=[bool]($body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains($entry[2])})
    }
    $init=$perf.Find('PerformanceTracerProvider',$true).FindMethod('Initialize').Body.Instructions
    $checks['no_op_tracer']=($init.Count -eq 3 -and $init[0].OpCode.Name -eq 'newobj' -and $init[0].Operand.ToString().Contains('NoOpPerformanceTracer::.ctor') -and $init[1].OpCode.Name -eq 'stsfld' -and $init[2].OpCode.Name -eq 'ret')
    $checks['unity_compatible_corlib']=-not [bool]($assembly.GetAssemblyRefs()|Where-Object{$_.Name -eq 'System.Private.CoreLib'})
    $checks['native_corner_resize']= [bool]($assembly.Find('FrostedGlassBackgroundView',$true).FindMethod('UpdateResize').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalRuntime::ResizeEnabled')})
    $checks['native_corner_overlay']= [bool]($assembly.Find('FrostedGlassBackgroundView',$true).FindMethod('UpdateCornerOverlay').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalRuntime::UpdateCorners')})
    $checks['native_activity_messages']= [bool]($assembly.Find('PipecatConversationController',$true).FindMethod('ProcessJsonText').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::Message')})
    $checks['native_typing_reaction']= [bool]($assembly.Find('PipecatConversationController',$true).FindMethod('SetUserTyping').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::Typing')})
    $checks['ptt_keeps_original_input']= [bool]($assembly.Find('WindowsUIController',$true).FindMethod('HandlePTTInput').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::EndInput')})
    $checks['continuous_keeps_original_input']= [bool]($assembly.Find('WindowsUIController',$true).FindMethod('UpdateContinuousPill').Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::EndInput')})
    if($checks.Values -contains $false){throw 'Recovery patch verification failed'}
    $checks|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $PSScriptRoot '..\outputs\20261113\character-recovery\il-checks.json') -Encoding utf8
    $checks|ConvertTo-Json
} finally{$assembly.Dispose();$perf.Dispose()}
