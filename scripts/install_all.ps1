param(
    [ValidateSet("all", "radk", "extras")]
    [string]$Suite = "all",
    [string]$PluginsRoot = (Join-Path $env:USERPROFILE ".gemini\config\plugins"),
    [switch]$SkipPip,
    [switch]$SkipCodex
)

$ErrorActionPreference = "Stop"

$WorkspaceRoot = Split-Path -Parent $PSScriptRoot
$RadkRoot = Join-Path $WorkspaceRoot "RADK"
$PluginsRoot = [IO.Path]::GetFullPath($PluginsRoot)

# Step A: Resolve single Python 3.11+ interpreter
$PythonExe = $null
if ($env:VIRTUAL_ENV -and (Test-Path (Join-Path $env:VIRTUAL_ENV "Scripts\python.exe"))) {
    $PythonExe = Join-Path $env:VIRTUAL_ENV "Scripts\python.exe"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $PythonExe = (Get-Command python).Source
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $PythonExe = "py"
} else {
    throw "Python 3.11+ is required but was not found on PATH."
}

$pyArgs = if ($PythonExe -eq "py") { @("-3") } else { @() }
$pyVer = & $PythonExe @pyArgs -c "import sys; assert sys.version_info >= (3, 11), f'Python 3.11+ required, got {sys.version}'; print(sys.executable, sys.version.split()[0])"
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.11+ check failed."
}
Write-Host "[AI-Tools] Using Python: $pyVer"

# Step B: Smart version-checked pip install (no duplicate install)
if (-not $SkipPip) {
    $reqPath = Join-Path $RadkRoot "requirements.txt"
    $missing = & $PythonExe @pyArgs -c "
import importlib.metadata as md, re
from pathlib import Path

def parse_ver(v):
    return tuple(int(x) for x in re.findall(r'\d+', v)[:3])

missing = []
for raw in Path(r'$reqPath').read_text(encoding='utf-8').splitlines():
    line = raw.strip()
    if not line or line.startswith('#'):
        continue
    pkg = re.split(r'[<>=!~]', line, 1)[0].strip()
    try:
        cur = parse_ver(md.version(pkg))
    except md.PackageNotFoundError:
        missing.append(line)
        continue
    ok = True
    for op, ver_str in re.findall(r'(>=|<=|==|!=|>|<)\s*([0-9]+(?:\.[0-9]+)*)', line):
        tgt = parse_ver(ver_str)
        if op == '>=' and not (cur >= tgt): ok = False
        elif op == '<=' and not (cur <= tgt): ok = False
        elif op == '>' and not (cur > tgt): ok = False
        elif op == '<' and not (cur < tgt): ok = False
        elif op == '==' and not (cur == tgt): ok = False
    if not ok:
        missing.append(line)

print('\n'.join(missing))
"
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to inspect Python package versions."
    }
    $toInstall = @($missing | Where-Object { $_ -and $_.Trim().Length -gt 0 })
    if ($toInstall.Count -eq 0) {
        Write-Host "[SKIP] Python dependencies already satisfied (mcp, pillow, pydantic, numpy)."
    } else {
        Write-Host "[AI-Tools] Installing missing/outdated packages: $($toInstall -join ', ')"
        & $PythonExe @pyArgs -m pip install --disable-pip-version-check @toInstall
        if ($LASTEXITCODE -ne 0) {
            throw "pip install failed."
        }
    }
}

# Step C: Verify global plugin name uniqueness and install plugins
$pluginDirs = @(
    (Join-Path $RadkRoot "plugins\radk-core"),
    (Join-Path $RadkRoot "plugins\radk-blender"),
    (Join-Path $RadkRoot "plugins\radk-viewer"),
    (Join-Path $WorkspaceRoot "plugins\rbx-combat-animation"),
    (Join-Path $WorkspaceRoot "plugins\rbx-game-ui-ux")
)
$seenNames = @{}
foreach ($pdir in $pluginDirs) {
    $manifest = Get-Content (Join-Path $pdir "plugin.json") -Raw | ConvertFrom-Json
    if ($seenNames.ContainsKey($manifest.name)) {
        throw "Duplicate plugin name '$($manifest.name)' in $pdir"
    }
    $seenNames[$manifest.name] = $true
}

if ($Suite -in @("all", "radk")) {
    powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $RadkRoot "scripts\install.ps1") -Plugin all -PluginsRoot $PluginsRoot
    if ($LASTEXITCODE -ne 0) { throw "RADK install.ps1 failed." }
}

if ($Suite -in @("all", "extras")) {
    $pyCmdForExtras = if ($PythonExe -eq "py") { "python" } else { $PythonExe }
    powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $WorkspaceRoot "scripts\install_plugins.ps1") -Plugin all -PluginsRoot $PluginsRoot -PythonExe $pyCmdForExtras
    if ($LASTEXITCODE -ne 0) { throw "Extras install_plugins.ps1 failed." }
}

# Step D: Sync Codex project config & skills (13 skills, zero duplicates)
if (-not $SkipCodex) {
    & $PythonExe @pyArgs (Join-Path $RadkRoot "integrations\codex\install.py")
    if ($LASTEXITCODE -ne 0) { throw "Codex install.py failed." }
}

# Step E: Unified Doctor & Verification
if ($Suite -in @("all", "radk")) {
    powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $RadkRoot "scripts\doctor.ps1") -Plugin all -PluginsRoot $PluginsRoot
    if ($LASTEXITCODE -ne 0) { throw "RADK doctor.ps1 reported failures." }
}

if ($Suite -in @("all", "extras")) {
    $validator = Join-Path $RadkRoot "core\validate_plugin.py"
    foreach ($extra in @("rbx-combat-animation", "rbx-game-ui-ux")) {
        $installedDir = Join-Path $PluginsRoot $extra
        & $PythonExe @pyArgs $validator $installedDir | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Installed plugin validation failed for $installedDir" }
        Write-Host "[PASS] Installed Plugin ($extra) - $installedDir"
    }
    $refsDir = Join-Path $PluginsRoot "rbx-game-ui-ux\References"
    $blueprintCount = (Get-ChildItem -Path $refsDir -Recurse -Filter "blueprint_tokens.png" -ErrorAction SilentlyContinue | Measure-Object).Count
    if (-not (Test-Path (Join-Path $refsDir "INDEX.md")) -or $blueprintCount -lt 7) {
        throw "UI Reference library incomplete in ${refsDir}: found $blueprintCount blueprint_tokens.png files (expected 7)."
    }
    $refCount = (Get-ChildItem -Path $refsDir -Recurse -Filter "ref_*.png" -ErrorAction SilentlyContinue | Measure-Object).Count
    if ($refCount -lt 28) {
        Write-Host "[WARN] UI Reference Library - 7/7 local blueprints ready, $refCount/28 remote DevForum refs downloaded (offline/partial network)."
    } else {
        Write-Host "[PASS] UI Reference Library - $blueprintCount blueprints + $refCount remote refs + INDEX.md in $refsDir"
    }
}

Write-Host "[AI-Tools] Setup complete."
