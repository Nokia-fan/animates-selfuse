$ErrorActionPreference = 'Stop'
$env:PIP_CACHE_DIR = Join-Path $PSScriptRoot 'download_cache\pip'
$env:TEMP = Join-Path $PSScriptRoot 'download_tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Path $env:PIP_CACHE_DIR,$env:TEMP -Force | Out-Null
# Separate environment; never adds these packages to the running bridge.
& (Join-Path $PSScriptRoot 'asr_benchmark_env\Scripts\python.exe') -m pip install --index-url https://mirrors.aliyun.com/pypi/simple --timeout 30 --retries 1 --progress-bar off funasr-onnx==0.4.10
if ($LASTEXITCODE -ne 0) { throw 'Benchmark dependencies were not installed; no runtime STT change made.' }
