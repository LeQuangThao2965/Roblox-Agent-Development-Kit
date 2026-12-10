$ErrorActionPreference = "Stop"

$RadkRoot = Split-Path -Parent $PSScriptRoot
Write-Host "[RADK] Recovering any stale Studio locks..."
python (Join-Path $RadkRoot "core\studio_lock.py") recover | Out-Null

$UiHtml = Join-Path $RadkRoot "packages\radk_viewer\ui\dist\app.html"
$UiDir = Join-Path $RadkRoot "packages\radk_viewer\ui"
if (-not (Test-Path $UiHtml) -and (Test-Path (Join-Path $UiDir "node_modules"))) {
    Write-Host "[RADK] Rebuilding radk-viewer UI bundle..."
    Push-Location $UiDir
    node build.mjs
    Pop-Location
}

Write-Host "[RADK] Reinstalling all RADK plugins..."
& (Join-Path $PSScriptRoot "install.ps1") -Plugin all

if ($env:ANTIGRAVITY_LS_ADDRESS -and $env:ANTIGRAVITY_CSRF_TOKEN) {
    $uri = "http://$($env:ANTIGRAVITY_LS_ADDRESS)/exa.language_server_pb.LanguageServerService/RefreshMcpServers"
    $headers = @{ "x-codeium-csrf-token" = $env:ANTIGRAVITY_CSRF_TOKEN }
    foreach ($srv in @("radk-blender_radk-blender-mcp", "radk-viewer_radk-viewer-mcp")) {
        try {
            Invoke-RestMethod -Uri $uri -Method Post -Headers $headers -ContentType "application/json" -Body "{`"serverName`":`"$srv`"}" | Out-Null
            Write-Host "[RADK] Refreshed MCP server: $srv"
        } catch {
            Write-Host "[WARN] Could not refresh $srv : $($_.Exception.Message)"
        }
    }
}

& (Join-Path $PSScriptRoot "doctor.ps1") -Plugin all
