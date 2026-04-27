# Backend başlatma scripti (PowerShell)
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

Write-Host "Backend başlatılıyor..." -ForegroundColor Green
Write-Host "Port: 8000" -ForegroundColor Yellow
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""

# Backend'i başlat
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000




