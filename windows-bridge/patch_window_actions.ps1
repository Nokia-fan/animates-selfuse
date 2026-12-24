$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -eq 'Core') { throw 'Use Windows PowerShell 5 to compile Unity-compatible helper.' }
$app = Join-Path $PSScriptRoot 'mod_workspace'
if (Get-CimInstance Win32_Process -Filter "name='Animates.exe'" | Where-Object { $_.ExecutablePath -ieq (Join-Path $app 'Animates.exe') }) { throw 'Close modified client before applying.' }
$managed = Join-Path $app 'Animates_Data\Managed'
$assembly = Join-Path $managed 'Assembly-CSharp.dll'
$backup = Join-Path $PSScriptRoot 'recovery-fix-backup-20261113'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$saved = Join-Path $backup 'Assembly-CSharp.dll'
if (-not (Test-Path -LiteralPath $saved)) { Copy-Item -LiteralPath $assembly -Destination $saved }
$helper = Join-Path $managed 'Animates.LocalWindows.dll'
if (Test-Path -LiteralPath $helper) { Copy-Item -LiteralPath $helper -Destination (Join-Path $backup 'Animates.LocalWindows.dll') -Force }
$compileDir = Join-Path $backup ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $compileDir | Out-Null
$compiled = Join-Path $compileDir 'Animates.LocalWindows.dll'
Add-Type -Path @((Join-Path $PSScriptRoot 'native-settings\LocalWindowActions.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalRuntime.cs'),(Join-Path $PSScriptRoot 'native-settings\LocalActivity.cs')) -OutputAssembly $compiled -OutputType Library
Copy-Item -LiteralPath $compiled -Destination $helper -Force
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
$mod = [dnlib.DotNet.ModuleDefMD]::Load($assembly)
$helperMod = [dnlib.DotNet.ModuleDefMD]::Load($helper)
try {
    $method = $mod.Find('UI.WebUI.WebUIWindowManager',$true).FindMethod('HandleChannel')
    if (-not ($method.Body.Instructions | Where-Object { $_.Operand -and $_.Operand.ToString().Contains('LocalWindowActions::Handle') })) {
        $first = $method.Body.Instructions[0]
        $prefix = @(
            [dnlib.DotNet.Emit.OpCodes]::Ldarg_1.ToInstruction(),
            [dnlib.DotNet.Emit.OpCodes]::Ldarg_2.ToInstruction(),
            [dnlib.DotNet.Emit.OpCodes]::Ldarg_3.ToInstruction(),
            [dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($mod.Import($helperMod.Find('LocalWindowActions',$true).FindMethod('Handle'))),
            [dnlib.DotNet.Emit.OpCodes]::Brfalse.ToInstruction($first),
            [dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction()
        )
        for($i=$prefix.Count-1;$i -ge 0;$i--) { $method.Body.Instructions.Insert(0,$prefix[$i]) }
    }
    foreach($entry in @(@('SceneLoader','Awake','Bootstrap'),@('WindowsUIController','UpdateData','Tick'))) {
        $target = $mod.Find($entry[0],$true).FindMethod($entry[1])
        if (-not $target -or -not $target.HasBody) { throw ('Missing hook: '+$entry[0]+'.'+$entry[1]) }
        if (-not ($target.Body.Instructions | Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalRuntime::'+$entry[2])})) {
            $call = [dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($mod.Import($helperMod.Find('LocalRuntime',$true).FindMethod($entry[2])))
            $target.Body.Instructions.Insert(0,$call)
            if ($entry[2] -eq 'Tick') { $target.Body.Instructions.Insert(0,[dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction()) }
        }
    }
    foreach($entry in @(@('PipecatConversationController','SetUserTyping','Typing',1),@('PipecatConversationController','ProcessJsonText','Message',1),@('WindowsAppLoop','OnUserSpeakDown','Voice',2),@('WindowsAppLoop','OnUserSpeakUp','Voice',3))) {
        $target=$mod.Find($entry[0],$true).FindMethod($entry[1])
        if(-not ($target.Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::'+$entry[2])})) {
            $target.Body.Instructions.Insert(0,[dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($mod.Import($helperMod.Find('LocalActivity',$true).FindMethod($entry[2]))))
            $load=if($entry[3] -eq 1){[dnlib.DotNet.Emit.OpCodes]::Ldarg_1.ToInstruction()}elseif($entry[3] -eq 2){[dnlib.DotNet.Emit.OpCodes]::Ldc_I4_1.ToInstruction()}else{[dnlib.DotNet.Emit.OpCodes]::Ldc_I4_0.ToInstruction()}
            $target.Body.Instructions.Insert(0,$load)
        }
    }
    $ptt=$mod.Find('WindowsUIController',$true).FindMethod('HandlePTTInput')
    if(-not ($ptt.Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('LocalActivity::EndInput')})) {
        $release=@($ptt.Body.Instructions|Where-Object{$_.Operand -and $_.Operand.ToString().Contains('ElectronProcessManager::SendHideInput')})[-1]
        if(-not $release){throw 'Missing native PTT release hide call'}
        $release.OpCode=[dnlib.DotNet.Emit.OpCodes]::Call
        $release.Operand=$mod.Import($helperMod.Find('LocalActivity',$true).FindMethod('EndInput'))
    }
    $pill=$mod.Find('WindowsUIController',$true).FindMethod('UpdateContinuousPill')
    foreach($instruction in $pill.Body.Instructions) {
        if($instruction.OpCode.Name -in @('call','callvirt') -and $instruction.Operand -and $instruction.Operand.ToString().Contains('ElectronProcessManager::SendHideInput')) {
            $instruction.OpCode=[dnlib.DotNet.Emit.OpCodes]::Call
            $instruction.Operand=$mod.Import($helperMod.Find('LocalActivity',$true).FindMethod('EndInput'))
        }
    }
    $bg=$mod.Find('FrostedGlassBackgroundView',$true)
    $resize=$bg.FindMethod('UpdateResize')
    foreach($instruction in $resize.Body.Instructions) {
        if($instruction.OpCode.Name -eq 'ldfld' -and $instruction.Operand.Name -eq 'contextMenuOpen') {
            $instruction.OpCode=[dnlib.DotNet.Emit.OpCodes]::Call
            $instruction.Operand=$mod.Import($helperMod.Find('LocalRuntime',$true).FindMethod('ResizeEnabled'))
        }
    }
    $corners=$bg.FindMethod('UpdateCornerOverlay')
    $corners.Body=[dnlib.DotNet.Emit.CilBody]::new()
    $corners.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction())
    $corners.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($mod.Import($helperMod.Find('LocalRuntime',$true).FindMethod('UpdateCorners'))))
    $corners.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
    foreach($name in @('Start','LateUpdate')) {
        $instructions=$mod.Find('CornerResizeOverlay',$true).FindMethod($name).Body.Instructions
        for($i=0;$i -lt $instructions.Count;$i++) {
            if($instructions[$i].OpCode.Name -eq 'ldc.r4' -and [math]::Abs([double]$instructions[$i].Operand-0.4) -lt 0.00001 -and $instructions[$i+1].OpCode.Name -ne 'div') { $instructions[$i].Operand=[single]0.8 }
        }
    }
    foreach($type in $mod.GetTypes()) {foreach($candidate in $type.Methods) {
        if($candidate.HasBody) {
            [uint32]$stack=0
            if(-not [dnlib.DotNet.Writer.MaxStackCalculator]::GetMaxStack($candidate.Body.Instructions,$candidate.Body.ExceptionHandlers,[ref]$stack)) {throw ('Invalid IL stack: '+$candidate.FullName)}
        }
    }}
    $mod.Write($assembly + '.window.tmp')
} finally { $mod.Dispose(); $helperMod.Dispose() }
Move-Item -LiteralPath ($assembly + '.window.tmp') -Destination $assembly -Force
Write-Host 'Original native channel dispatcher extended; original resize callback retained.'
# The shipped no-op provider preserves the tracing contract without initializing Sentry.
# Returning from SentryInitialization alone left this separate constructor throwing in
# scene loading, speech and character interruption paths.
$perfPath = Join-Path $managed 'Performance.Runtime.dll'
$perfBackup = Join-Path $backup 'Performance.Runtime.dll'
if (-not (Test-Path -LiteralPath $perfBackup)) { Copy-Item -LiteralPath $perfPath -Destination $perfBackup }
$perf = [dnlib.DotNet.ModuleDefMD]::Load($perfPath)
try {
    $provider = $perf.Find('PerformanceTracerProvider',$true)
    $init = $provider.FindMethod('Initialize')
    $ctor = $perf.Find('NoOpPerformanceTracer',$true).FindDefaultConstructor()
    $field = $provider.Fields | Where-Object { $_.Name -eq '_instance' }
    if (-not $ctor -or -not $field) { throw 'No-op telemetry contract missing.' }
    $init.Body = [dnlib.DotNet.Emit.CilBody]::new()
    $init.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Newobj.ToInstruction($ctor))
    $init.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Stsfld.ToInstruction($field))
    $init.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
    $perf.Write($perfPath+'.local.tmp')
} finally { $perf.Dispose() }
Move-Item -LiteralPath ($perfPath+'.local.tmp') -Destination $perfPath -Force
Write-Host 'Original no-op performance tracer selected; scene/speech contracts preserved.'
