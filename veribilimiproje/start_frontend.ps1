# Frontend başlatma scripti (PowerShell)
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location "$scriptPath\frontend"

Write-Host "Frontend başlatılıyor..." -ForegroundColor Green
Write-Host "Port: 8080" -ForegroundColor Yellow
Write-Host "URL: http://localhost:8080" -ForegroundColor Cyan
Write-Host ""
Write-Host "Durdurmak için Ctrl+C" -ForegroundColor Yellow
Write-Host ""

# Frontend'i başlat
python -m http.server 8080




