[CmdletBinding()]
param(
    [string]$PrivateRoot,
    [string]$RuntimeConfig,
    [switch]$Json
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$candidates = @(
    $env:RULEMESH_PYTHON,
    (Join-Path $repoRoot '.venv\Scripts\python.exe'),
    (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python314\python.exe')
)
$pythonPath = $candidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
if (-not $pythonPath) { throw 'Python runtime not found; set RULEMESH_PYTHON.' }
$arguments = @('-B', '-X', 'utf8', (Join-Path $PSScriptRoot 'flclash_provider_status.py'))
if ($PrivateRoot) { $arguments += @('--private-root', $PrivateRoot) }
if ($RuntimeConfig) { $arguments += @('--runtime-config', $RuntimeConfig) }
if ($Json) { $arguments += '--json' }
& $pythonPath @arguments
exit $LASTEXITCODE
