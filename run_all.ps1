# 전체 갱신: 바탕화면 kdic-deposit-insurance 폴더에서  .\run_all.ps1 202609
param([string]$End = "202606")
$ErrorActionPreference = "Stop"; $env:PYTHONIOENCODING = "utf-8"
Set-Location $PSScriptRoot
python src/collect.py $End
foreach ($s in "to_long","build_panel","analysis","trend_check","exclusion_check","fund_burden") { Write-Host "== $s"; python "src/$s.py" }
Write-Host "완료: results 폴더와 figures 폴더를 확인하세요"
