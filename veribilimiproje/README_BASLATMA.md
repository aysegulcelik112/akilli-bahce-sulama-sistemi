# 🚀 Hızlı Başlatma Kılavuzu

## Servisleri Başlatma

### Yöntem 1: Otomatik Başlatma (Önerilen)

```powershell
.\start_all.ps1
```

Bu script hem backend hem frontend'i başlatır ve tarayıcıyı açar.

### Yöntem 2: Manuel Başlatma

#### Backend'i Başlat:
```powershell
cd backend
python run.py
```

#### Frontend'i Başlat (Yeni bir terminal):
```powershell
cd frontend
python -m http.server 8080
```

### Yöntem 3: Frontend Script ile
```powershell
.\start_frontend.ps1
```

## Erişim Adresleri

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000
- **API Dokümantasyonu**: http://localhost:8000/docs

## Sorun Giderme

### ERR_CONNECTION_REFUSED Hatası

1. **Port Kontrolü:**
   ```powershell
   netstat -ano | findstr :8080
   netstat -ano | findstr :8000
   ```

2. **Servisleri Yeniden Başlat:**
   - Tüm Python process'lerini durdur
   - `start_all.ps1` scriptini çalıştır

3. **Firewall Kontrolü:**
   - Windows Firewall'un portları engellemediğinden emin olun

4. **Tarayıcı:**
   - Tarayıcı cache'ini temizleyin (Ctrl+Shift+Delete)
   - Farklı bir tarayıcı deneyin
   - Gizli modda açın (Ctrl+Shift+N)

5. **Port Çakışması:**
   - Başka bir uygulama portları kullanıyor olabilir
   - Port numaralarını değiştirin veya çakışan uygulamayı kapatın

## Servisleri Durdurma

PowerShell pencerelerini kapatın veya:
```powershell
Get-Process | Where-Object {$_.ProcessName -eq "python"} | Stop-Process -Force
```

## Test

Backend'in çalıştığını test etmek için:
```powershell
curl http://localhost:8000/health
```

Frontend'in çalıştığını test etmek için:
```powershell
curl http://localhost:8080
```




