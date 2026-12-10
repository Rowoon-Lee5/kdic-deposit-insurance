# Full refresh. Run in this folder:  powershell -ExecutionPolicy Bypass -File .\run_all.ps1 202609
# (ASCII only on purpose: Windows PowerShell 5 misreads non-ASCII in a .ps1 without BOM)
param([string]$End = "202606")
$ErrorActionPreference = "Stop"; $env:PYTHONIOENCODING = "utf-8"
Set-Location $PSScriptRoot
function Step($name, $argList) {
    Write-Host "== $name"
    & python @argList
    if ($LASTEXITCODE -ne 0) { throw "step failed: $name (exit $LASTEXITCODE)" }
}
Step "collect" @("src/collect.py", $End)
foreach ($s in "to_long","build_panel","analysis","trend_check","exclusion_check","fund_burden") { Step $s @("src/$s.py") }
Write-Host "DONE: see results\ and figures\"
