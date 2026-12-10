param(
    [ValidateSet("all", "radk-core", "radk-blender", "radk-viewer")]
    [string]$Plugin = "all"
)

$ErrorActionPreference = "Stop"
$PluginsRoot = Join-Path $env:USERPROFILE ".gemini\config\plugins"
$Targets = if ($Plugin -eq "all") { @("radk-core", "radk-blender", "radk-viewer") } else { @($Plugin) }

foreach ($name in $Targets) {
    $TargetLink = Join-Path $PluginsRoot $name
    if (-not (Test-Path $TargetLink)) {
        Write-Host "[RADK] $name is not installed at $TargetLink"
        continue
    }
    $item = Get-Item $TargetLink -Force
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        cmd /c rmdir "`"$TargetLink`"" | Out-Null
        Write-Host "[RADK] Removed $name junction at $TargetLink."
    } else {
        Remove-Item -Path $TargetLink -Recurse -Force
        Write-Host "[RADK] Removed $name directory at $TargetLink."
    }
}
