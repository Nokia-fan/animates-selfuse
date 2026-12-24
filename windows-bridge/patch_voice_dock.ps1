param([switch]$InspectOnly)
$ErrorActionPreference='Stop'
$managed=Join-Path $PSScriptRoot 'mod_workspace\Animates_Data\Managed'
$path=Join-Path $managed 'Assembly-CSharp.dll'
Add-Type -Path (Join-Path $PSScriptRoot '..\reverse\tools\dnspy-worker\dnlib.dll')
if(-not $InspectOnly){
 $exe=Join-Path $PSScriptRoot 'mod_workspace\Animates.exe'
 if(Get-CimInstance Win32_Process -Filter "name='Animates.exe'" | Where-Object {$_.ExecutablePath -ieq $exe}){throw 'Stop modified client first'}
 $backup=(Get-Content (Join-Path $PSScriptRoot 'native_runtime\voice-dock-backup-path.txt') -Raw).Trim()
 if(-not(Test-Path (Join-Path $PSScriptRoot ('..\'+$backup+'\work\mod_workspace\Animates_Data\Managed\Assembly-CSharp.dll')))){throw 'Recoverable backup required'}
}
$m=[dnlib.DotNet.ModuleDefMD]::Load($path);$h=[dnlib.DotNet.ModuleDefMD]::Load((Join-Path $managed 'Animates.LocalWindows.dll'))
try{
 $method=$m.Find('GlobalHotkeys.GlobalHotkeys',$true).FindMethod('OnHotkeyFired')
 $call=$h.Find('LocalDesktop',$true).FindMethod('AllowHotkey')
 $calls=@($method.Body.Instructions|Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalDesktop::AllowHotkey')})
 if(-not $InspectOnly -and $calls.Count -eq 0){
  $first=$method.Body.Instructions[0]
  $prefix=@([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction(),[dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($m.Import($call)),[dnlib.DotNet.Emit.OpCodes]::Brtrue.ToInstruction($first),[dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
  for($i=0;$i -lt $prefix.Count;$i++){$method.Body.Instructions.Insert($i,$prefix[$i])}
  $method.Body.OptimizeBranches()
 }
 [uint32]$stack=0;$valid=[dnlib.DotNet.Writer.MaxStackCalculator]::GetMaxStack($method.Body.Instructions,$method.Body.ExceptionHandlers,[ref]$stack)
 $calls=@($method.Body.Instructions|Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalDesktop::AllowHotkey')})
 if(-not $valid -or $calls.Count -ne 1){throw 'Hotkey IL guard failed'}
 $polls=@()
 foreach($spec in @(@('HandlePTTInput',$true),@('HandleShowAreaInput',$false))){
  $poll=$m.Find('WindowsUIController',$true).FindMethod($spec[0]);$guard=$h.Find('LocalDesktop',$true).FindMethod('AllowPolling')
  $existing=@($poll.Body.Instructions|Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalDesktop::AllowPolling')})
  if(-not $InspectOnly -and $existing.Count -eq 0){
   $first=$poll.Body.Instructions[0];$flag=if($spec[1]){[dnlib.DotNet.Emit.OpCodes]::Ldc_I4_1.ToInstruction()}else{[dnlib.DotNet.Emit.OpCodes]::Ldc_I4_0.ToInstruction()}
   $prefix=@([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction(),$flag,[dnlib.DotNet.Emit.OpCodes]::Call.ToInstruction($m.Import($guard)),[dnlib.DotNet.Emit.OpCodes]::Brtrue.ToInstruction($first),[dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
   for($i=0;$i -lt $prefix.Count;$i++){$poll.Body.Instructions.Insert($i,$prefix[$i])};$poll.Body.OptimizeBranches()
  }
  [uint32]$max=0;$ok=[dnlib.DotNet.Writer.MaxStackCalculator]::GetMaxStack($poll.Body.Instructions,$poll.Body.ExceptionHandlers,[ref]$max)
  $guards=@($poll.Body.Instructions|Where-Object {$_.Operand -and $_.Operand.ToString().Contains('LocalDesktop::AllowPolling')})
  if(-not $ok -or $guards.Count -ne 1){throw 'Polling IL guard failed'}
  $polls+=@{method=$spec[0];valid_stack=$ok;guards=$guards.Count}
 }
 if(-not $InspectOnly){$m.Write($path+'.voice.tmp')}
 $result=@{method='GlobalHotkeys.GlobalHotkeys.OnHotkeyFired';valid_stack=$valid;guards=$calls.Count;polling=$polls}
}finally{$m.Dispose();$h.Dispose()}
if(-not $InspectOnly){Move-Item -LiteralPath ($path+'.voice.tmp') -Destination $path -Force}
$result|ConvertTo-Json|Set-Content (Join-Path $PSScriptRoot 'native_runtime\voice-dock-il.json') -Encoding utf8
$result|ConvertTo-Json -Compress
