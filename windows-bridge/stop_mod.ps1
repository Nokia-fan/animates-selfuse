$ErrorActionPreference = 'Stop'
$stateFile = Join-Path $PSScriptRoot 'mod_runtime\runtime-state.json'
if (-not (Test-Path -LiteralPath $stateFile)) { throw 'No verified launch record. No process was stopped.' }
$state = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
$expectedClientTicks = if ($state.client_started_utc) { ([datetime]$state.client_started_utc).ToUniversalTime().Ticks } else { $null }
$expectedBridgeTicks = if ($state.bridge_started_utc) { ([datetime]$state.bridge_started_utc).ToUniversalTime().Ticks } else { $null }
$client = if ($state.client_pid) { Get-CimInstance Win32_Process -Filter "ProcessId = $($state.client_pid)" } else { $null }
if ($client) {
    if ($client.ExecutablePath -ine $state.client_path -or $client.CreationDate.ToUniversalTime().Ticks -ne $expectedClientTicks) {
        throw 'Client identity changed. No process was stopped.'
    }
    Stop-Process -Id $client.ProcessId
    Write-Host "Stopped verified modified client PID $($client.ProcessId)."
}
$bridgePort = if ($state.bridge_port) { [int]$state.bridge_port } else { 18080 }
try { $health = Invoke-RestMethod -Uri "http://127.0.0.1:$bridgePort/health" -TimeoutSec 2 } catch { $health = $null }
if ($health) {
    $nativeOwnerUsed = $false
    if ($health.service -ne 'animates-local-bridge' -or $health.instance -ne $state.bridge_instance -or $health.pid -ne $state.bridge_pid) {
        $nativeOwnerPath = Join-Path $PSScriptRoot 'mod_runtime\native-bridge-owner.json'
        $nativeOwner = if (Test-Path -LiteralPath $nativeOwnerPath) { Get-Content -LiteralPath $nativeOwnerPath -Raw | ConvertFrom-Json } else { $null }
        if ($health.service -ne 'animates-local-bridge' -or -not $nativeOwner -or $nativeOwner.bridge_pid -ne $health.pid) {
            throw 'Bridge instance changed and has no native ownership receipt. No listener was stopped.'
        }
        $expectedBridgeTicks = ([datetime]$nativeOwner.bridge_started_utc).ToUniversalTime().Ticks
        $nativeOwnerUsed = $true
    }
    $bridge = Get-CimInstance Win32_Process -Filter "ProcessId = $($health.pid)"
    $expectedScript = Join-Path $PSScriptRoot 'bridge_server.py'
    $timeMatches = $bridge -and ([math]::Abs($bridge.CreationDate.ToUniversalTime().Ticks-$expectedBridgeTicks) -le $(if($nativeOwnerUsed){10000}else{0}))
    if (-not $bridge -or $bridge.CommandLine -notlike "*$expectedScript*" -or -not $timeMatches) {
        throw 'Bridge script identity changed. No listener was stopped.'
    }
    Stop-Process -Id $bridge.ProcessId
    Write-Host "Stopped verified bridge PID $($bridge.ProcessId)."
}
