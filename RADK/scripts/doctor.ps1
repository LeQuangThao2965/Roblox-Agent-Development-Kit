param(
    [ValidateSet("all", "radk-core", "radk-blender", "radk-viewer")]
    [string]$Plugin = "all",
    [string]$PluginsRoot = (Join-Path $env:USERPROFILE ".gemini\config\plugins")
)

$ErrorActionPreference = "Continue"

$RadkRoot = Split-Path -Parent $PSScriptRoot
$Validator = Join-Path $RadkRoot "core\validate_plugin.py"
$PluginsRoot = [IO.Path]::GetFullPath($PluginsRoot)
$Failed = 0

function Check-Step($Name, [bool]$Ok, $Detail) {
    if ($Ok) {
        Write-Host "[PASS] $Name - $Detail"
    } else {
        Write-Host "[FAIL] $Name - $Detail"
        $script:Failed++
    }
}

Check-Step "RADK Root" (Test-Path $RadkRoot) $RadkRoot

$pyVer = python --version 2>&1
Check-Step "Python" ($LASTEXITCODE -eq 0) "$pyVer"

python -c "import mcp, PIL, pydantic, numpy; print('deps-ok')" 2>&1 | Out-Null
Check-Step "Python Deps" ($LASTEXITCODE -eq 0) "mcp, pillow, pydantic, numpy"

$blenderExe = $env:RADK_BLENDER_BIN
if (-not $blenderExe) {
    $cmd = Get-Command blender -ErrorAction SilentlyContinue
    if ($cmd) { $blenderExe = $cmd.Source }
}
if (-not $blenderExe) {
    $foundBlender = Get-ChildItem "C:\Program Files\Blender Foundation\Blender *\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
    if ($foundBlender) { $blenderExe = $foundBlender.FullName }
}
Check-Step "Blender CLI" ($null -ne $blenderExe -and (Test-Path $blenderExe)) $(if ($blenderExe) { $blenderExe } else { "Not found" })

$RequiredFiles = @{
    "radk-core" = @(
        "plugin.json",
        "hooks.json",
        "hooks\studio_lock_hook.py",
        "rules\AGENTS.md",
        "skills\radk-playtest\SKILL.md",
        "skills\radk-evidence\SKILL.md",
        "skills\radk-studio-ops\SKILL.md",
        "agents\radk-researcher.md",
        "agents\radk-playtester.md",
        "agents\radk-coder.md",
        "agents\radk-reviewer.md"
    )
    "radk-blender" = @(
        "plugin.json",
        "mcp_config.json",
        "server\mcp_entry.py",
        "rules\AGENTS.md",
        "skills\radk-blender-modeling\SKILL.md",
        "skills\radk-blender-qa\SKILL.md",
        "skills\radk-blender-export\SKILL.md",
        "skills\radk-blender-art-direction\SKILL.md",
        "skills\radk-blender-art-review\SKILL.md",
        "agents\radk-asset-artist.md",
        "agents\radk-art-critic.md"
    )
    "radk-viewer" = @(
        "plugin.json",
        "mcp_config.json",
        "server\mcp_entry.py",
        "rules\AGENTS.md",
        "skills\radk-viewer-evidence\SKILL.md"
    )
}

$Targets = if ($Plugin -eq "all") { @("radk-core", "radk-blender", "radk-viewer") } else { @($Plugin) }

foreach ($name in $Targets) {
    $src = Join-Path $RadkRoot "plugins\$name"
    $dst = Join-Path $PluginsRoot $name

    python $Validator $src | Out-Null
    Check-Step "Manifest & Schema ($name)" ($LASTEXITCODE -eq 0) $src

    $missing = @()
    foreach ($rel in $RequiredFiles[$name]) {
        if (-not (Test-Path (Join-Path $dst $rel))) {
            $missing += $rel
        }
    }
    Check-Step "Installed Plugin ($name)" ($missing.Count -eq 0) $(if ($missing.Count -eq 0) { $dst } else { "Missing: $($missing -join ', ')" })
    $marker = Join-Path $dst ".radk_root"
    $rootMatches = (Test-Path $marker) -and ((Get-Content -LiteralPath $marker -Raw -Encoding UTF8).Trim() -eq $RadkRoot)
    Check-Step "Installed checkout ($name)" $rootMatches "Run install.ps1 after moving the checkout"
}

$LocksDir = Join-Path $RadkRoot "runtime\locks"
Check-Step "Locks Dir" (Test-Path $LocksDir) $LocksDir

$ropilotHits = Get-ChildItem -Path (Join-Path $RadkRoot "plugins"), (Join-Path $RadkRoot "packages") -Recurse -File -ErrorAction SilentlyContinue | Select-String -Pattern "ropilot" -SimpleMatch
Check-Step "Zero Ropilot Refs" ($null -eq $ropilotHits -or $ropilotHits.Count -eq 0) "plugins & packages"

if ($env:ANTIGRAVITY_LS_ADDRESS -and $env:ANTIGRAVITY_CSRF_TOKEN) {
    try {
        $uri = "http://$($env:ANTIGRAVITY_LS_ADDRESS)/exa.language_server_pb.LanguageServerService/GetAllPlugins"
        $headers = @{ "x-codeium-csrf-token" = $env:ANTIGRAVITY_CSRF_TOKEN }
        $wsUri = ([System.Uri]($RadkRoot.Replace('\', '/'))).AbsoluteUri
        $resp = Invoke-RestMethod -Uri $uri -Method Post -Headers $headers -ContentType "application/json" -Body "{`"workspaceUris`":[`"$wsUri`"]}"
        foreach ($name in $Targets) {
            $found = $resp.plugins | Where-Object { $_.name -eq $name }
            Check-Step "LS Plugin Discovery ($name)" ($null -ne $found) "GetAllPlugins $name"
        }
    } catch {
        Check-Step "LS Plugin Discovery" $false $_.Exception.Message
    }
} else {
    Write-Host "[INFO] LS env vars not set; skipping GetAllPlugins check."
}

if ($Failed -gt 0) {
    Write-Host "[RADK] Doctor finished with $Failed failure(s)."
    exit 1
}
Write-Host "[RADK] Doctor passed all checks."
exit 0
