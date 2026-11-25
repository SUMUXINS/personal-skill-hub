$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Push-Location $Root
try {
    git rev-parse --is-inside-work-tree | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Not a Git repository yet. Create/clone it before using sync.' }
    git pull --ff-only
    if ($LASTEXITCODE -ne 0) { throw 'git pull failed' }
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root 'scripts/install-windows.ps1')
    if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
} finally {
    Pop-Location
}
