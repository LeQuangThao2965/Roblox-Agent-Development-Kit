$ErrorActionPreference = "Stop"

$RadkRoot = Split-Path -Parent $PSScriptRoot
if (Test-Path (Join-Path $RadkRoot ".git")) {
    Push-Location $RadkRoot
    $remotes = git remote 2>$null
    if ($remotes) {
        Write-Host "[RADK] Pulling latest changes..."
        git pull --ff-only
    } else {
        Write-Host "[RADK] Local git repository (no remote configured); skipping pull."
    }
    Pop-Location
}

$UiDir = Join-Path $RadkRoot "packages\radk_viewer\ui"
if (Test-Path (Join-Path $UiDir "node_modules")) {
    Write-Host "[RADK] Rebuilding radk-viewer UI bundle..."
    Push-Location $UiDir
    node build.mjs
    Pop-Location
}

& (Join-Path $PSScriptRoot "repair.ps1")
