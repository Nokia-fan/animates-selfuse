$ErrorActionPreference = "Stop"
$dnlibPath = "G:\animates\reverse\tools\dnspy-worker\dnlib.dll"
$bridgeSettings = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'bridge_config.json') -Raw | ConvertFrom-Json
$bridgePort = if ($bridgeSettings.port) { [int]$bridgeSettings.port } else { 18080 }
if ($bridgePort -lt 1024 -or $bridgePort -gt 65535) { throw 'Invalid bridge port.' }
$localApiUrl = "http://127.0.0.1:$bridgePort"
Add-Type -Path $dnlibPath

$targetDir = "G:\animates\work\mod_workspace\Animates_Data\Managed"

Write-Host "--- Patching Config.Runtime.dll ---"
$configDll = Join-Path $targetDir "Config.Runtime.dll"
$modConfig = [dnlib.DotNet.ModuleDefMD]::Load($configDll)
$buildConfig = $modConfig.Find("BuildConfig", $true)
$applyOverrides = $buildConfig.FindMethod("ApplyOverrides")
$patchedApiUrl = $false
foreach ($ins in $applyOverrides.Body.Instructions) {
    if ($ins.OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and ($ins.Operand -eq "https://api.animates.ai" -or $ins.Operand -match '^http://127\.0\.0\.1:\d+$')) {
        $ins.Operand = $localApiUrl
        $patchedApiUrl = $true
        Write-Host "Set ApiUrl to $localApiUrl"
    }
    if ($ins.OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Ldstr -and ($ins.Operand -eq "prod" -or $ins.Operand -eq "dev")) {
        $ins.Operand = "dev"
        Write-Host "Set Environment to dev for full Debug.Log output"
    }
}
if (-not $patchedApiUrl) {
    throw "Could not find https://api.animates.ai in BuildConfig.ApplyOverrides"
}
$tempConfig = $configDll + ".tmp"
$modConfig.Write($tempConfig)
$modConfig.Dispose()
Move-Item -Path $tempConfig -Destination $configDll -Force
Write-Host "Config.Runtime.dll patched successfully."

Write-Host "--- Patching Assembly-CSharp.dll ---"
$assemblyDll = Join-Path $targetDir "Assembly-CSharp.dll"
$modAssembly = [dnlib.DotNet.ModuleDefMD]::Load($assemblyDll)

# 1. LoginService.get_HasStoredAuth -> return true
$loginService = $modAssembly.Find("LoginService", $true)
$hasAuth = $loginService.FindMethod("get_HasStoredAuth")
$hasAuth.Body.Instructions.Clear()
$hasAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldc_I4_1.ToInstruction())
$hasAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
Write-Host "LoginService.get_HasStoredAuth -> ldc.i4.1; ret"

# 2. LoginService.get_IsOnboardingComplete -> return true
$onboarding = $loginService.FindMethod("get_IsOnboardingComplete")
$onboarding.Body.Instructions.Clear()
$onboarding.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldc_I4_1.ToInstruction())
$onboarding.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
Write-Host "LoginService.get_IsOnboardingComplete -> ldc.i4.1; ret"

# 3. LoginService.LoadAuth -> return ("local_bypass_token", "local_user")
$loadAuth = $loginService.FindMethod("LoadAuth")
# Find constructor for ValueTuple<string, string>
$tupleCtor = $null
foreach ($ins in $loadAuth.Body.Instructions) {
    if ($ins.OpCode.Code -eq [dnlib.DotNet.Emit.Code]::Newobj) {
        $tupleCtor = $ins.Operand
        break
    }
}
if ($null -eq $tupleCtor) {
    throw "Could not find ValueTuple constructor in LoadAuth"
}
$loadAuth.Body.Instructions.Clear()
$loadAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldstr.ToInstruction("local_bypass_token"))
$loadAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ldstr.ToInstruction("local_user"))
$loadAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Newobj.ToInstruction($tupleCtor))
$loadAuth.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
Write-Host "LoginService.LoadAuth -> local_bypass_token, local_user"

# 4. WindowsUIController.HandleAuthInvalidated -> empty ret
$uiController = $modAssembly.Find("WindowsUIController", $true)
$handleAuthInv = $uiController.FindMethod("HandleAuthInvalidated")
$handleAuthInv.Body.Instructions.Clear()
$handleAuthInv.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
Write-Host "WindowsUIController.HandleAuthInvalidated -> ret"

# 5. SingleInstanceMutex.Acquire -> empty ret
$singleMutex = $modAssembly.Find("SingleInstanceMutex", $true)
$acquire = $singleMutex.FindMethod("Acquire")
$acquire.Body.ExceptionHandlers.Clear()
$acquire.Body.Instructions.Clear()
$acquire.Body.Instructions.Add([dnlib.DotNet.Emit.OpCodes]::Ret.ToInstruction())
Write-Host "SingleInstanceMutex.Acquire -> ret"

$tempAssembly = $assemblyDll + ".tmp"
$modAssembly.Write($tempAssembly)
$modAssembly.Dispose()
Move-Item -Path $tempAssembly -Destination $assemblyDll -Force
Write-Host "Assembly-CSharp.dll patched successfully."

