param([switch]$InspectOnly)
$ErrorActionPreference='Stop'
$managed=Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed'
$path=Join-Path $managed 'Assembly-CSharp.dll'
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
if(-not $InspectOnly){
    $exe=Join-Path $PSScriptRoot 'mod_workspace\Animates.exe'
    if(Get-CimInstance Win32_Process -Filter "name='Animates.exe'" | Where-Object {$_.ExecutablePath -ieq $exe}){throw 'Stop verified modified client before patching.'}
    $backup=(Get-Content (Join-Path $PSScriptRoot 'native_runtime\desktop-window-backup-path.txt') -Raw).Trim()
    $saved=Join-Path (Join-Path $PSScriptRoot '..') (Join-Path $backup 'Assembly-CSharp.dll')
    if(-not(Test-Path -LiteralPath $saved)){throw 'Recoverable original assembly backup is required.'}
}
$m=[dnlib.DotNet.ModuleDefMD]::Load($path)
$h=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path $managed 'Animates.LocalWindows.dll'))
$report=[Collections.Generic.List[object]]::new()
try{
    foreach($spec in @(@('WindowsAPI','MinimizeWindow','HideCharacter',1),@('WindowsAPI','ShowMainWindow','RestoreCharacter',0),@('WindowsAPI','ActivateWindow','SafeActivate',1),@('WindowsUIController','OnSystemForegroundChanged','ForegroundChanged',2))){
        $method=$m.Find($spec[0],$true).FindMethod($spec[1]);$helper=$h.Find('LocalDesktop',$true).FindMethod($spec[2])
        if(-not $method -or -not $helper -or -not $method.HasBody){throw 'Unexpected desktop contract'}
        if(-not $InspectOnly){
            $method.Body=[dnlib.DotNet.Emit.CilBody]::new()
            if($spec[3] -eq 0){$getter=$m.Find('WindowsAPI',$true).FindMethod('get_MainHwnd');$method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($getter))}
            else{$method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction());if($spec[3] -eq 2){$method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldarg_1.ToInstruction())}}
            $method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($m.Import($helper)))
            $method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
        }
        [uint32]$stack=0
        $valid=[dnlib.DotNet.Writer.MaxStackCalculator]::GetMaxStack($method.Body.Instructions,$method.Body.ExceptionHandlers,[ref]$stack)
        $calls=@($method.Body.Instructions|Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalDesktop::'+$spec[2])})
        if(-not $valid -or $calls.Count -ne 1){throw 'Desktop IL contract failed'}
        $report.Add([pscustomobject]@{method=$spec[0]+'.'+$spec[1];helper=$spec[2];valid_stack=$valid;instructions=$method.Body.Instructions.Count})
    }
    if(-not $InspectOnly){$m.Write($path+'.desktop.tmp')}
}finally{$m.Dispose();$h.Dispose()}
if(-not $InspectOnly){Move-Item -LiteralPath ($path+'.desktop.tmp') -Destination $path -Force}
$report|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'native_runtime\desktop-il-20261119.json') -Encoding utf8
$report|ConvertTo-Json -Compress
