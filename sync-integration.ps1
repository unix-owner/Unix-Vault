<#
.SYNOPSIS
  Mirror the Unix Vault Flask integration from the host app into integration/app.

.DESCRIPTION
  The host app repo is the source of truth. This copies the vault files, the
  seed data and the "18. vault" CSS section into this repo so the whole Unix
  Vault product stays in one place.

.PARAMETER AppDir
  Host app folder (contains modules/, routes/, templates/, static/, tests/,
  vault_seed/).

.EXAMPLE
  powershell -File .\sync-integration.ps1 -AppDir "C:\ult checkier\app"
#>
param(
  [string]$AppDir = "C:\ult checkier\app"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Dst = Join-Path $Root "integration\app"

$files = @(
  "modules\unix_vault.py",
  "routes\vault_api.py",
  "templates\vault.html",
  "static\js\vault.js",
  "tests\vault_engine.py",
  "tests\vault_api.py"
)

foreach ($rel in $files) {
  $from = Join-Path $AppDir $rel
  $to = Join-Path $Dst $rel
  if (-not (Test-Path $from)) { throw "missing source: $from" }
  New-Item -ItemType Directory -Force (Split-Path $to) | Out-Null
  Copy-Item $from $to -Force
}

$seedFrom = Join-Path $AppDir "vault_seed"
$seedTo = Join-Path $Dst "vault_seed"
if (-not (Test-Path $seedFrom)) { throw "missing source: $seedFrom" }
if (Test-Path $seedTo) { Remove-Item $seedTo -Recurse -Force }
Copy-Item $seedFrom $seedTo -Recurse

$cssPath = Join-Path $AppDir "static\css\ui.css"
$marker = "/* --------------------------------------------------------------- 18. vault */"
$css = Get-Content $cssPath -Raw
$idx = $css.IndexOf($marker)
if ($idx -lt 0) { throw "section 18 marker not found in $cssPath" }
Set-Content -Path (Join-Path $Dst "static\css\vault.css") -Value $css.Substring($idx) -Encoding utf8

Write-Host "integration synced from $AppDir"
