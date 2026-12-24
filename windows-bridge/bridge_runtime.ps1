function Read-AnimatesBridgeHealth([int]$Port) {
    try { return Invoke-RestMethod -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 3 } catch { return $null }
}

function Ensure-AnimatesBridge([string]$WorkDir, [int]$Port, [switch]$Reload) {
    $runtimeDir = Join-Path $WorkDir 'mod_runtime'
    New-Item -ItemType Directory -Path $runtimeDir -Force | Out-Null
    $stateFile = Join-Path $runtimeDir 'runtime-state.json'
    $health = Read-AnimatesBridgeHealth $Port
    if ($health.service -eq 'animates-local-bridge' -and $health.diagnostics_version -eq 6 -and -not $Reload) { return $health }
    $listeners = @(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
    if ($listeners.Count) {
        if (-not $health -or $health.service -ne 'animates-local-bridge' -or -not (Test-Path -LiteralPath $stateFile)) {
            throw 'Port is occupied by an unverified service. No process was stopped.'
        }
        $previous = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        $nativeOwnerUsed = $false
        if ($health.pid -ne $previous.bridge_pid -or $health.instance -ne $previous.bridge_instance) {
            $nativeOwnerPath = Join-Path $runtimeDir 'native-bridge-owner.json'
            $nativeOwner = if (Test-Path -LiteralPath $nativeOwnerPath) { Get-Content -LiteralPath $nativeOwnerPath -Raw | ConvertFrom-Json } else { $null }
            if ($nativeOwner -and $nativeOwner.bridge_pid -eq $health.pid) {
                $previous.bridge_pid = $health.pid
                $previous.bridge_instance = $health.instance
                $previous.bridge_started_utc = $nativeOwner.bridge_started_utc
                $nativeOwnerUsed = $true
            }
        }
        $process = Get-CimInstance Win32_Process -Filter "ProcessId = $($health.pid)"
        $script = Join-Path $WorkDir 'bridge_server.py'
        $timeMatches = $process -and ([math]::Abs($process.CreationDate.ToUniversalTime().Ticks - ([datetime]$previous.bridge_started_utc).ToUniversalTime().Ticks) -le $(if($nativeOwnerUsed){10000}else{0}))
        if ($health.pid -ne $previous.bridge_pid -or $health.instance -ne $previous.bridge_instance -or
            -not $process -or $process.CommandLine -notlike "*$script*" -or
            -not $timeMatches) {
            throw 'Previous bridge identity changed; no process was stopped.'
        }
        $owned = Get-Process -Id $process.ProcessId
        Stop-Process -InputObject $owned -Force
        if (-not $owned.WaitForExit(5000)) { throw 'Previous bridge is still exiting. Retry later; no other process was stopped.' }
        Write-Host 'Reloaded verified previous bridge. Role process was left running.'
    }
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $python = Join-Path $WorkDir 'bridge_env\Scripts\python.exe'
    $script = Join-Path $WorkDir 'bridge_server.py'
    Start-Process -FilePath $python -ArgumentList '-u',('"' + $script + '"') -WorkingDirectory $WorkDir -WindowStyle Hidden -RedirectStandardOutput (Join-Path $runtimeDir "bridge-$stamp.stdout.log") -RedirectStandardError (Join-Path $runtimeDir "bridge-$stamp.stderr.log") | Out-Null
    $deadline = (Get-Date).AddSeconds(45)
    do {
        Start-Sleep -Milliseconds 500
        $health = Read-AnimatesBridgeHealth $Port
    } while (($health.service -ne 'animates-local-bridge' -or $health.diagnostics_version -ne 6) -and (Get-Date) -lt $deadline)
    if ($health.service -ne 'animates-local-bridge' -or $health.diagnostics_version -ne 6) { throw "Bridge startup failed. Inspect $runtimeDir" }
    $state = if (Test-Path -LiteralPath $stateFile) { Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json } else { [pscustomobject]@{} }
    $state | Add-Member -NotePropertyMembers @{
        bridge_pid = $health.pid; bridge_instance = $health.instance; bridge_port = $Port
        bridge_started_utc = (Get-CimInstance Win32_Process -Filter "ProcessId = $($health.pid)").CreationDate.ToUniversalTime().ToString('o')
    } -Force
    $state | ConvertTo-Json | Set-Content -LiteralPath $stateFile -Encoding utf8
    return $health
}
