param(
    [ValidateSet("all", "radk-core", "radk-blender", "radk-viewer")]
    [string]$Plugin = "all",
    [string]$PluginsRoot = (Join-Path $env:USERPROFILE ".gemini\config\plugins")
)

$ErrorActionPreference = "Stop"

$RadkRoot = Split-Path -Parent $PSScriptRoot
$Validator = Join-Path $RadkRoot "core\validate_plugin.py"
$PluginsRoot = [IO.Path]::GetFullPath($PluginsRoot)

foreach ($dir in @((Join-Path $RadkRoot "runtime\locks"), (Join-Path $RadkRoot "evidence"), $PluginsRoot)) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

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
    $PluginSource = Join-Path $RadkRoot "plugins\$name"
    $TargetDir = Join-Path $PluginsRoot $name

    Write-Host "[RADK] Validating $name..."
    python $Validator $PluginSource
    if ($LASTEXITCODE -ne 0) {
        throw "Plugin validation failed for $PluginSource"
    }

    if (Test-Path $TargetDir) {
        $item = Get-Item $TargetDir -Force
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Plugin destination is a link: $TargetDir. Use an ordinary directory or a different -PluginsRoot."
        }
    } else {
        New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
    }

    Copy-Item -Path (Join-Path $PluginSource "*") -Destination $TargetDir -Recurse -Force

    $sourceRelFiles = @{}
    Get-ChildItem -Path $PluginSource -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($PluginSource.Length).TrimStart('\')
        $sourceRelFiles[$rel] = $true
    }
    Get-ChildItem -Path $TargetDir -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($TargetDir.Length).TrimStart('\')
        if ($rel -ne ".radk_root" -and -not $sourceRelFiles.ContainsKey($rel)) {
            Remove-Item -LiteralPath $_.FullName -Force
        }
    }

    [System.IO.File]::WriteAllText((Join-Path $TargetDir ".radk_root"), $RadkRoot, [System.Text.UTF8Encoding]::new($false))

    foreach ($rel in $RequiredFiles[$name]) {
        $full = Join-Path $TargetDir $rel
        if (-not (Test-Path $full)) {
            throw "Install verification failed for ${name}: missing $full"
        }
    }

    Write-Host "[RADK] Installed $name via in-place copy: $TargetDir"
}
