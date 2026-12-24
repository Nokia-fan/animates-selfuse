param([int]$ClientTimeoutSeconds = 360)
$ErrorActionPreference = 'Stop'
$workDir = $PSScriptRoot
$appDir = Join-Path $workDir 'mod_workspace'
$appExe = Join-Path $appDir 'Animates.exe'
$pythonExe = Join-Path $workDir 'bridge_env\Scripts\python.exe'
$bridgeScript = Join-Path $workDir 'bridge_server.py'
$runtimeDir = Join-Path $workDir 'mod_runtime'
function Get-LocalSHA256([string]$Path) {
    $stream = [IO.File]::OpenRead($Path)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($hasher.ComputeHash($stream)).Replace('-','').ToLowerInvariant() }
    finally { $hasher.Dispose(); $stream.Dispose() }
}
New-Item -ItemType Directory -Path $runtimeDir -Force | Out-Null
try {
    $configText = [IO.File]::ReadAllText((Join-Path $workDir 'bridge_config.json'), [Text.Encoding]::UTF8)
    $config = ConvertFrom-Json -InputObject $configText -ErrorAction Stop
} catch { throw 'Local configuration could not be read as UTF-8 JSON. Configuration contents were withheld.' }
$bridgePort = if ($null -ne $config.port) { [int]$config.port } else { 18080 }
if ($bridgePort -lt 1024 -or $bridgePort -gt 65535) { throw 'Invalid configured bridge port.' }
Add-Type -Path (Join-Path $workDir '..\reverse\tools\dnspy-worker\dnlib.dll')
$configModule = [dnlib.DotNet.ModuleDefMD]::Load((Join-Path $appDir 'Animates_Data\Managed\Config.Runtime.dll'))
try {
    $expectedEndpoint = "http://127.0.0.1:$bridgePort"
    $configStrings = @($configModule.Find('BuildConfig',$true).FindMethod('ApplyOverrides').Body.Instructions | Where-Object { $_.OpCode.Name -eq 'ldstr' } | ForEach-Object { $_.Operand })
    if ($expectedEndpoint -notin $configStrings) { throw 'Bridge config and patched client endpoint differ. No client was launched.' }
} finally { $configModule.Dispose() }
. (Join-Path $workDir 'bridge_runtime.ps1')
foreach ($path in @($appExe, $pythonExe, $bridgeScript)) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing required file: $path" }
}
$health = Ensure-AnimatesBridge $workDir $bridgePort
Write-Host "Bridge verified: PID $($health.pid), model $($health.model), port $bridgePort"
$runningApps = @(Get-CimInstance Win32_Process -Filter "name = 'Animates.exe'")
$otherApps = @($runningApps | Where-Object { $_.ExecutablePath -and $_.ExecutablePath -ine $appExe })
if ($otherApps.Count) { throw 'Another Animates installation is running. Close it first; no process was stopped.' }
$currentApp = $runningApps | Where-Object { $_.ExecutablePath -ieq $appExe } | Select-Object -First 1
$clientLog = Join-Path ([Environment]::GetFolderPath('UserProfile')) 'AppData\LocalLow\Animation Inc_\animation\Player.log'
if (-not $currentApp) {
    $clientLog = Join-Path $runtimeDir ('client-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
    $client = Start-Process -FilePath $appExe -ArgumentList '-logFile',('"' + $clientLog + '"') -WorkingDirectory $appDir -PassThru
    $clientProcessId = $client.Id
} else {
    $clientProcessId = $currentApp.ProcessId
    # A previous launch may use a dedicated log file.
    if ($currentApp.CommandLine -match '-logFile\s+"([^"]+)"') { $clientLog = $Matches[1] }
    Write-Host "Reusing modified client PID $clientProcessId; no second instance launched."
}
$clientInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $clientProcessId"
$identityDeadline = (Get-Date).AddSeconds(15)
while ($clientInfo -and -not $clientInfo.ExecutablePath -and (Get-Date) -lt $identityDeadline) {
    Start-Sleep -Milliseconds 500
    $clientInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $clientProcessId"
}
if (-not $clientInfo -or $clientInfo.ExecutablePath -ine $appExe) { throw 'Client executable path could not be verified; do not treat this as a successful launch.' }
$record = [ordered]@{
    client_pid = $clientProcessId
    client_path = $clientInfo.ExecutablePath
    client_started_utc = $clientInfo.CreationDate.ToUniversalTime().ToString('o')
    bridge_pid = $health.pid
    bridge_instance = $health.instance
    bridge_port = $bridgePort
    bridge_started_utc = (Get-CimInstance Win32_Process -Filter "ProcessId = $($health.pid)").CreationDate.ToUniversalTime().ToString('o')
    client_log = $clientLog
    state = 'starting'
    assembly_sha256 = Get-LocalSHA256 (Join-Path $appDir 'Animates_Data\Managed\Assembly-CSharp.dll')
    config_sha256 = Get-LocalSHA256 (Join-Path $appDir 'Animates_Data\Managed\Config.Runtime.dll')
}
$stateFile = Join-Path $runtimeDir 'runtime-state.json'
$record | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
Write-Host "Modified client path: $($record.client_path)"
Write-Host "Waiting for boot and local WebSocket (up to $ClientTimeoutSeconds seconds)."
$deadline = (Get-Date).AddSeconds($ClientTimeoutSeconds)
$nextNotice = Get-Date
do {
    if (-not (Get-Process -Id $clientProcessId -ErrorAction SilentlyContinue)) {
        $record.state = 'client_exited'
        $record | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
        throw "Modified client exited before readiness. Log: $clientLog"
    }
    $health = Read-AnimatesBridgeHealth $bridgePort
    $bootDone = $false
    if (Test-Path -LiteralPath $clientLog) {
        $bootDone = [bool](Select-String -LiteralPath $clientLog -SimpleMatch '[Boot] app-loop awake done' -Quiet)
    }
    if ($bootDone -and $health -and $health.connected_clients -gt 0) {
        $record.state = 'boot_and_bridge_ready_ui_unverified'
        $record | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
        Write-Host 'Boot and bridge connection verified. Visible UI and a real conversation still require verification.'
        Write-Host 'Open the role context menu -> Settings for API, prompts, diary and memory. No browser window is opened.'
        exit 0
    }
    if ((Get-Date) -ge $nextNotice) {
        Write-Host "Still starting: boot=$bootDone, bridge clients=$($health.connected_clients); log=$clientLog"
        $nextNotice = (Get-Date).AddSeconds(15)
    }
    Start-Sleep -Seconds 1
} while ((Get-Date) -lt $deadline)
$record.state = 'readiness_timeout_process_left_running'
$record | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
throw "Readiness timed out. Client left running for diagnosis; this is NOT a successful launch. Log: $clientLog"
