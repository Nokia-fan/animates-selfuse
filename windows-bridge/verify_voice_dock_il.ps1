$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
$backup=(Get-Content (Join-Path $PSScriptRoot 'native_runtime\voice-dock-backup-path.txt') -Raw).Trim()
$before=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path (Join-Path $PSScriptRoot '..') (Join-Path $backup 'work\mod_workspace\Animates_Data\Managed\Assembly-CSharp.dll')))
$after=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed\Assembly-CSharp.dll'))
try {
    $old=@{};foreach($type in $before.GetTypes()){foreach($method in $type.Methods){if($method.HasBody){$old[$method.FullName]=(@($method.Body.Instructions|ForEach-Object {$_.ToString()}) -join "`n")}}}
    $changed=[Collections.Generic.List[string]]::new();$count=0
    foreach($type in $after.GetTypes()){foreach($method in $type.Methods){if($method.HasBody){
        $count++;if(-not $old.ContainsKey($method.FullName)){throw 'Unexpected managed method added'}
        $value=@($method.Body.Instructions|ForEach-Object {$_.ToString()}) -join "`n"
        if($old[$method.FullName] -cne $value){$changed.Add($type.FullName+'.'+$method.Name)}
    }}}
    $expected=@('GlobalHotkeys.GlobalHotkeys.OnHotkeyFired','WindowsUIController.HandlePTTInput','WindowsUIController.HandleShowAreaInput')
    if($count -ne $old.Count -or $changed.Count -ne 3 -or @($changed|Where-Object {$_ -notin $expected}).Count){throw 'Managed changes exceeded the three authorized background shortcut methods'}
    $result=[pscustomobject]@{passed=$true;method_bodies_compared=$count;changed_methods=@($changed);scope='Instruction text comparison against recoverable pre-change assembly; no original strings emitted'}
    $result|ConvertTo-Json -Depth 4|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'native_runtime\voice-dock-il-delta.json') -Encoding utf8
    $result|ConvertTo-Json -Depth 4 -Compress
}finally{$before.Dispose();$after.Dispose()}
