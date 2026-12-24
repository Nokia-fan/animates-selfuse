param([switch]$InspectOnly)
$ErrorActionPreference='Stop'
$assembly=Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Assembly-CSharp.dll'
$backup=Join-Path $PSScriptRoot 'followup-debug-backup-20261114-212939'
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
if(-not $InspectOnly) {
    $exe=Join-Path $PSScriptRoot 'mod_workspace\Animates.exe'
    if(Get-CimInstance Win32_Process -Filter "Name='Animates.exe'" | Where-Object {$_.ExecutablePath -ieq $exe}) {throw 'Stop modified client before patching.'}
    New-Item -ItemType Directory -Path $backup -Force | Out-Null
    $saved=Join-Path $backup 'Assembly-CSharp.dll'
    if(-not(Test-Path -LiteralPath $saved)){Copy-Item -LiteralPath $assembly -Destination $saved}
}
$m=[dnlib.DotNet.ModuleDefMD]::Load($assembly)
try {
    $method=@($m.Find('SceneBackgroundsController',$true).Methods | Where-Object {$_.Name -eq 'ChangeActiveBackground' -and $_.MethodSig.Params.Count -eq 3 -and $_.MethodSig.Params[1].FullName -eq 'System.Int32'})
    if($method.Count -ne 1){throw 'Expected unique integer-background overload'}
    $body=$method[0].Body;$ins=$body.Instructions
    $removes=@(0..($ins.Count-1) | Where-Object {$ins[$_].Operand -and $ins[$_].Operand.ToString().Contains('::RemoveAt(System.Int32)')})
    if($removes.Count -ne 1){throw 'Unexpected background removal structure'}
    $end=$removes[0]
    $already=($end+4 -lt $ins.Count -and $ins[$end+4].OpCode.Name -eq 'call' -and $ins[$end+4].Operand.ToString().Contains('::ChangeActiveBackground(SceneBackgroundsData,SceneBackgroundsData/BackgroundData,System.Boolean)'))
    if(-not $already -and -not $InspectOnly) {
        $start=$end-7
        $expected='ldarg.0,ldloc.s,ldarg.2,call,ldarg.0,ldfld,ldloc.s,callvirt'
        if(($ins[$start..$end] | ForEach-Object {$_.OpCode.Name}) -join ',' -ne $expected){throw 'Unrecognized IL; no mutation performed'}
        if(-not $ins[$start+3].Operand.ToString().Contains('::ChangeActiveBackground(SceneBackgroundsData,SceneBackgroundsData/BackgroundData,System.Boolean)') -or -not $ins[$start+5].Operand.ToString().Contains('::unloadingBackgrounds')){throw 'Unexpected background call or list'}
        if($body.ExceptionHandlers.Count){throw 'Unexpected exception handlers'}
        $first=$ins[$start];$newFirst=$ins[$start+4];$block=@($ins[$start..$end])
        foreach($instruction in $ins) {
            if($instruction.Operand -is [dnlib.DotNet.Emit.Instruction]) {
                if([object]::ReferenceEquals($instruction.Operand,$first)){$instruction.Operand=$newFirst}
                elseif($block -contains $instruction.Operand){throw 'Unexpected incoming branch into reorder block'}
            }
        }
        # Detach the reused background BEFORE the immediate switch clears/snaps
        # unloadingBackgrounds. Its original post-switch RemoveAt used a stale index.
        for($i=0;$i -lt 8;$i++){$ins.RemoveAt($start)}
        $reordered=@($block[4..7]) + @($block[0..3])
        for($i=0;$i -lt 8;$i++){$ins.Insert($start+$i,$reordered[$i])}
        [uint32]$stack=0
        if(-not [dnlib.DotNet.Writer.MaxStackCalculator]::GetMaxStack($ins,$body.ExceptionHandlers,[ref]$stack)){throw 'Invalid patched IL stack'}
        $body.SimplifyBranches();$body.OptimizeBranches()
        $m.Write($assembly+'.background.tmp')
    }
    if($InspectOnly -and -not $already){throw 'Background reuse order has not been repaired'}
}finally{$m.Dispose()}
if(-not $InspectOnly -and -not $already){Move-Item -LiteralPath ($assembly+'.background.tmp') -Destination $assembly -Force}
Write-Output '{"background_detached_before_switch":true,"scope":"IL ordering; live transitions require separate validation"}'
