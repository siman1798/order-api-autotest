$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
New-Item -ItemType Directory -Force -Path 'reports' | Out-Null
python -m pytest -q --html=reports/report.html --self-contained-html --cov=app --cov-report=term-missing --cov-report=html:reports/coverage
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host 'Reports: reports/report.html and reports/coverage/index.html'
