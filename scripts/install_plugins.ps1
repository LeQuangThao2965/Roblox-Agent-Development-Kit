param(
    [ValidateSet("all", "rbx-combat-animation", "rbx-game-ui-ux")]
    [string]$Plugin = "all",
    [string]$PluginsRoot = (Join-Path $env:USERPROFILE ".gemini\config\plugins"),
    [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"

$WorkspaceRoot = Split-Path -Parent $PSScriptRoot
$Validator = Join-Path $WorkspaceRoot "RADK\core\validate_plugin.py"
$PluginsRoot = [IO.Path]::GetFullPath($PluginsRoot)

if (-not (Test-Path $PluginsRoot)) {
    New-Item -ItemType Directory -Path $PluginsRoot -Force | Out-Null
}

$Targets = if ($Plugin -eq "all") { @("rbx-combat-animation", "rbx-game-ui-ux") } else { @($Plugin) }

foreach ($name in $Targets) {
    $PluginSource = Join-Path $WorkspaceRoot "plugins\$name"
    $TargetDir = Join-Path $PluginsRoot $name

    Write-Host "[AI-Tools] Validating $name..."
    & $PythonExe $Validator $PluginSource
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

    if ($name -eq "rbx-game-ui-ux") {
        $RefBuilder = Join-Path $PluginSource "scripts\build_ui_references.py"
        if (Test-Path $RefBuilder) {
            Write-Host "[AI-Tools] Ensuring UI reference library is populated..."
            & $PythonExe $RefBuilder --skip-existing
            if ($LASTEXITCODE -ne 0) {
                throw "Failed to build UI references via $RefBuilder"
            }
        }
    }

    Copy-Item -Path (Join-Path $PluginSource "*") -Destination $TargetDir -Recurse -Force

    $sourceRelFiles = @{}
    Get-ChildItem -Path $PluginSource -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($PluginSource.Length).TrimStart('\')
        $sourceRelFiles[$rel] = $true
    }
    Get-ChildItem -Path $TargetDir -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring($TargetDir.Length).TrimStart('\')
        if (-not $sourceRelFiles.ContainsKey($rel)) {
            Remove-Item -LiteralPath $_.FullName -Force
        }
    }

    Write-Host "[AI-Tools] Installed $name via in-place copy: $TargetDir"
}
