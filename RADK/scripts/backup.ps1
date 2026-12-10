param(
    [string]$OutputDir = "",
    [string]$PrivateTermsFile = ""
)

$ErrorActionPreference = "Stop"
$RadkRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutputDir) {
    $OutputDir = Join-Path $RadkRoot "runtime\backups"
}

$Scanner = Join-Path $PSScriptRoot "security_scan.py"
$ScanArgs = @("--backup", $OutputDir)
if ($PrivateTermsFile) {
    $ScanArgs += @("--private-terms-file", $PrivateTermsFile)
}
python $Scanner @ScanArgs
exit $LASTEXITCODE
