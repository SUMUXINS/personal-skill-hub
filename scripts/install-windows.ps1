$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
  & py -3 (Join-Path $Root 'scripts/hub.py') verify
  if ($LASTEXITCODE -ne 0) { throw 'Skill verification failed' }
  & py -3 (Join-Path $Root 'scripts/hub.py') install @args
  if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
  & py -3 (Join-Path $Root 'scripts/hub.py') doctor
} else {
  $Python3 = Get-Command python -ErrorAction SilentlyContinue
  if (-not $Python3) { throw 'Python 3 not found. Install Python 3 first.' }
  & python (Join-Path $Root 'scripts/hub.py') verify
  if ($LASTEXITCODE -ne 0) { throw 'Skill verification failed' }
  & python (Join-Path $Root 'scripts/hub.py') install @args
  if ($LASTEXITCODE -ne 0) { throw 'Installation failed' }
  & python (Join-Path $Root 'scripts/hub.py') doctor
}
if ($LASTEXITCODE -ne 0) { throw 'Installation diagnostics returned an error' }
