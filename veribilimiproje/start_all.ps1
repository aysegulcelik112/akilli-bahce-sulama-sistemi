# Tüm servisleri başlatma scripti
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptPath

Write-Host "═══════════════════════════════════════" -ForegroundColor Green
Write-Host "Akıllı Bahçe Sulama Sistemi" -ForegroundColor Green
Write-Host "═══════════════════════════════════════" -ForegroundColor Green
Write-Host ""

# Backend'i başlat
Write-Host "1. Backend başlatılıyor..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptPath\backend'; python run.py" -WindowStyle Minimized

Start-Sleep -Seconds 3

# Frontend'i başlat
Write-Host "2. Frontend başlatılıyor..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$scriptPath\frontend'; python -m http.server 8080" -WindowStyle Minimized

Start-Sleep -Seconds 2

# Tarayıcıyı aç
Write-Host "3. Tarayıcı açılıyor..." -ForegroundColor Yellow
Start-Process "http://localhost:8080"

Write-Host ""
Write-Host "✅ Tüm servisler başlatıldı!" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Backend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "📚 API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "🖥️  Frontend: http://localhost:8080" -ForegroundColor Cyan
Write-Host ""
Write-Host "Servisleri durdurmak için PowerShell pencerelerini kapatın." -ForegroundColor Yellow
Write-Host ""




