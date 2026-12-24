$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -eq 'Core') { throw 'Run with Windows PowerShell (powershell.exe) so imported reflection types use the Unity-compatible framework.' }
$workDir = $PSScriptRoot
$appDir = Join-Path $workDir 'mod_workspace'
if (Get-CimInstance Win32_Process -Filter "name = 'Animates.exe'" | Where-Object { $_.ExecutablePath -ieq (Join-Path $appDir 'Animates.exe') }) {
    throw 'Close the modified client before applying native-mode DLL changes.'
}
Add-Type -Path (Join-Path $workDir '..\reverse\tools\dnspy-worker\dnlib.dll')
$backup = Join-Path $workDir 'native-rebuild-backup-20261112'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
$report = [Collections.Generic.List[string]]::new()
function Set-ReturnVoid($Module, [string]$TypeName, [string]$MethodName) {
    $type = $Module.Find($TypeName,$true)
    if (-not $type) { throw "Type missing: $TypeName" }
    $method = $type.FindMethod($MethodName)
    if (-not $method -or $method.ReturnType.FullName -ne 'System.Void') { throw "Unexpected signature: $TypeName.$MethodName" }
    $method.Body = [dnlib.DotNet.Emit.CilBody]::new()
    $method.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
    $report.Add("Disabled $TypeName.$MethodName")
}
function Save-Module($Module, [string]$Path) {
    $dest = Join-Path $backup ([IO.Path]::GetFileName($Path))
    if (-not (Test-Path -LiteralPath $dest)) { Copy-Item -LiteralPath $Path -Destination $dest }
    $Module.Write($Path + '.native.tmp')
    $Module.Dispose()
    Move-Item -LiteralPath ($Path + '.native.tmp') -Destination $Path -Force
}
$assemblyPath = Join-Path $appDir 'Animates_Data\Managed\Assembly-CSharp.dll'
$module = [dnlib.DotNet.ModuleDefMD]::Load($assemblyPath)
try {
    # Complete the updater callback locally; a bare ret would leave boot awaiting it.
    $update = $module.Find('LauncherUpdateService',$true).FindMethod('CheckForUpdates')
    $update.Body = [dnlib.DotNet.Emit.CilBody]::new()
    $end = [dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction()
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction())
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Brfalse.ToInstruction($end))
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldarg_0.ToInstruction())
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldstr.ToInstruction('upToDate'))
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldnull.ToInstruction())
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldnull.ToInstruction())
    $invoke = $module.Import([Action[string,string,string]].GetMethod('Invoke'))
    $update.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Callvirt.ToInstruction($invoke))
    $update.Body.Instructions.Add($end)
    $report.Add('Updater callback completes locally; no launcher request')
    # An empty IEnumerator preserves coroutine contracts without a feature-flag poll.
    $flags = $module.Find('PostHogFeatureFlagService',$true).FindMethod('Run')
    $flags.Body = [dnlib.DotNet.Emit.CilBody]::new()
    $flags.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldc_I4_0.ToInstruction())
    $flags.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Newarr.ToInstruction($module.CorLibTypes.Object.TypeDefOrRef))
    $flags.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Callvirt.ToInstruction($module.Import([Array].GetMethod('GetEnumerator'))))
    $flags.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
    $report.Add('Disabled native PostHog feature-flag polling')
    Set-ReturnVoid $module 'WindowsUIController' 'HandleLogout'
    $subscriptions = $module.Find('UI.WebUI.WebUIManager',$true).FindMethod('SetSubscriptionsEnabled')
    if ($subscriptions.Body.Instructions[0].OpCode.Name -ne 'ldc.i4.0' -or $subscriptions.Body.Instructions[1].OpCode.Name -ne 'starg.s') {
        $subscriptions.Body.Instructions.Insert(0,[dnlib.DotNet.Emit.OpCodes]::Starg_S.ToInstruction($subscriptions.Parameters[1]))
        $subscriptions.Body.Instructions.Insert(0,[dnlib.DotNet.Emit.OpCodes]::Ldc_I4_0.ToInstruction())
    }
    $report.Add('Native WebUI subscription gating flag forced off for local mode')
    Save-Module $module $assemblyPath
} catch { $module.Dispose(); throw }
$sentryPath = Join-Path $appDir 'Animates_Data\Managed\io.sentry.unity.runtime.dll'
$module = [dnlib.DotNet.ModuleDefMD]::Load($sentryPath)
try { Set-ReturnVoid $module 'Sentry.Unity.SentryInitialization' 'Init'; Save-Module $module $sentryPath }
catch { $module.Dispose(); throw }
$runtime = Join-Path $workDir 'native_runtime'
New-Item -ItemType Directory -Path $runtime -Force | Out-Null
$report | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $runtime 'native-patch-report.json') -Encoding utf8
$report | Write-Host
