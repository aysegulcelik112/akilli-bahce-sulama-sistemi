# 🌱 Akıllı Bahçe Sulama Sistemi

Donanım + Backend + Frontend + AI entegrasyonlu tam kapsamlı bahçe sulama yönetim sistemi.

## 📋 Proje Özeti

Bu proje, toprak nem sensöründen veri toplayan, hava durumu API'sini kullanan, yapay zekâ ile sulama tahmini yapan ve hem web arayüzünde hem donanım tarafında sulama kararını gösteren uçtan uca bir sistemdir.

## 🏗️ Proje Yapısı

```
veribilimiproje/
├── hardware/              # ESP32 donanım kodu
│   └── esp32.ino
├── backend/               # Python FastAPI backend
│   ├── main.py           # Ana uygulama
│   ├── models/           # Veritabanı modelleri
│   ├── routers/          # API endpoint'leri
│   ├── ml/               # Makine öğrenmesi modülü
│   └── requirements.txt  # Python bağımlılıkları
├── frontend/             # Web arayüzü
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── README.md
```

## 🚀 Kurulum ve Çalıştırma

### 1. Backend Kurulumu

```bash
# Backend klasörüne git
cd backend

# Python sanal ortamı oluştur (önerilir)
python -m venv venv

# Sanal ortamı aktifleştir
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Bağımlılıkları yükle
pip install -r requirements.txt

# OpenWeatherMap API anahtarını ayarla (isteğe bağlı)
# Windows PowerShell:
$env:OPENWEATHER_API_KEY="your_api_key_here"
# Linux/Mac:
export OPENWEATHER_API_KEY="your_api_key_here"

# Backend'i başlat
# Yöntem 1: Direkt uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Yöntem 2: run.py scripti ile
python run.py
```

Backend başarıyla çalıştığında:
- API dokümantasyonu: http://localhost:8000/docs
- Ana sayfa: http://localhost:8000

### 2. Frontend Kurulumu

Frontend statik dosyalardan oluşur. İki yöntemle çalıştırabilirsiniz:

#### Yöntem 1: Backend üzerinden (Önerilen)
Backend çalışırken: http://localhost:8000/app

#### Yöntem 2: Yerel sunucu ile
```bash
# Frontend klasörüne git
cd frontend

# Python HTTP sunucusu ile (Python 3)
python -m http.server 8080

# Veya Node.js http-server ile
npx http-server -p 8080
```

Sonra tarayıcıda: http://localhost:8080

**Not:** Frontend'deki `API_BASE_URL` değerini backend adresinize göre güncelleyin (`frontend/app.js` dosyasında).

### 3. Donanım Kurulumu (ESP32)

#### Gereksinimler
- ESP32 veya ESP8266 geliştirme kartı
- Toprak nem sensörü (analog çıkışlı)
- 5V/12V su pompası
- Rele modülü (pompa kontrolü için)
- 3x LED (yeşil, sarı, kırmızı)
- Jumper kablolar
- Güç kaynağı

#### Bağlantılar
```
ESP32 Pin    → Bileşen
GPIO 34      → Toprak Nem Sensörü (Analog)
GPIO 2       → Rele (Pompa kontrolü)
GPIO 4       → LED Yeşil
GPIO 5       → LED Sarı
GPIO 18      → LED Kırmızı
```

#### Kod Yükleme
1. Arduino IDE'yi kurun
2. ESP32 board desteğini ekleyin (Board Manager'dan)
3. Gerekli kütüphaneleri yükleyin:
   - WiFi (ESP32 built-in)
   - HTTPClient (ESP32 built-in)
   - ArduinoJson (Library Manager'dan yükleyin)

4. `hardware/esp32.ino` dosyasını açın
5. WiFi bilgilerini güncelleyin:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```

6. Backend URL'ini güncelleyin:
   ```cpp
   const char* backendUrl = "http://192.168.1.100:8000";
   ```
   (Kendi bilgisayarınızın IP adresini girin)

7. Kodu ESP32'ye yükleyin

## 📡 API Endpoint'leri

### Sensör Verisi
- `POST /api/sensor` - Sensör verisi gönder
- `GET /api/sensor/history` - Sensör geçmişi

### Hava Durumu
- `GET /api/weather/{city}` - Şehir hava durumu

### AI Tahmin
- `POST /api/predict` - Yeni tahmin yap
- `GET /api/predict/history` - Tahmin geçmişi

### Donanım Kontrol
- `GET /api/control?device_id={id}` - Sulama kontrol komutu

## 🤖 Makine Öğrenmesi Modeli

Sistem RandomForestClassifier kullanarak sulama ihtiyacını tahmin eder.

**Girdi Özellikleri:**
- Nem yüzdesi
- Sıcaklık
- Hava nemi
- Yağış ihtimali
- Son 10 nem ortalaması
- Son 5 tahmin sonucu ortalaması

**Çıktı:**
- `True`: Sulama gerekli
- `False`: Sulama gereksiz
- Güvenilirlik skoru (0-1)

Model ilk çalıştırmada sentetik veri ile otomatik eğitilir. Gerçek projede gerçek sensör verileriyle yeniden eğitilmelidir.

## 🎨 Frontend Özellikleri

- **Hava Durumu Paneli**: Şehir seçimi ve anlık hava durumu bilgisi
- **Toprak Nem Paneli**: Anlık nem değeri ve Chart.js ile grafik
- **AI Tahmin Paneli**: Yapay zekâ tahmin sonuçları ve geçmiş
- **İstatistikler**: Toplam kayıt, son nem, son tahmin
- **Veri Tabloları**: Sensör ve tahmin geçmişi tabloları

## 🔧 Yapılandırma

### Backend Yapılandırması

**Veritabanı:** SQLite (varsayılan) veya PostgreSQL
- SQLite: Otomatik oluşturulur (`smart_garden.db`)
- PostgreSQL: `DATABASE_URL` environment variable'ı ile ayarlanır

**OpenWeatherMap API:**
- Ücretsiz API anahtarı: https://openweathermap.org/api
- `OPENWEATHER_API_KEY` environment variable'ı ile ayarlanır
- API anahtarı yoksa varsayılan değerler kullanılır

### Donanım Yapılandırması

`hardware/esp32.ino` dosyasında:
- WiFi SSID ve şifre
- Backend URL
- Pin numaraları (gerekirse)
- Okuma aralığı (READ_INTERVAL)

## 🧪 Test Etme

### Backend Testi

#### Otomatik Test Scripti (Önerilen)

```bash
cd backend
python test_api.py
```

Bu script tüm API endpoint'lerini test eder.

#### Manuel Test (cURL)

```bash
# Health check
curl http://localhost:8000/health

# Sensör verisi gönder (simülasyon)
curl -X POST http://localhost:8000/api/sensor \
  -H "Content-Type: application/json" \
  -d '{"device_id":"ESP32_001","moisture_percent":45.5,"raw_value":2048}'

# Hava durumu
curl http://localhost:8000/api/weather/Istanbul

# Tahmin yap
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"device_id":"ESP32_001","city":"Istanbul"}'

# Kontrol komutu
curl http://localhost:8000/api/control?device_id=ESP32_001
```

### Frontend Testi

1. Backend'in çalıştığından emin olun
2. Frontend'i açın
3. Şehir seçin ve hava durumunu kontrol edin
4. "Yeni Tahmin Yap" butonuna tıklayın
5. Tabloların dolduğunu kontrol edin

## 📝 Notlar

- **Simülasyon Modu**: Donanım yoksa backend'e manuel olarak sensör verisi gönderebilirsiniz
- **Model Eğitimi**: İlk çalıştırmada model otomatik eğitilir (`ml_model.pkl` dosyası oluşturulur)
- **CORS**: Production'da CORS ayarlarını güvenlik için kısıtlayın
- **API Anahtarı**: OpenWeatherMap API anahtarı olmadan da çalışır (varsayılan değerler kullanılır)

## 🐛 Sorun Giderme

### Backend başlamıyor
- Python versiyonunu kontrol edin (3.8+)
- Bağımlılıkların yüklendiğinden emin olun
- Port 8000'in kullanılabilir olduğunu kontrol edin

### Frontend API'ye bağlanamıyor
- `frontend/app.js` dosyasındaki `API_BASE_URL` değerini kontrol edin
- Backend'in çalıştığından emin olun
- CORS ayarlarını kontrol edin

### ESP32 bağlanamıyor
- WiFi bilgilerini kontrol edin
- Backend URL'ini kontrol edin (IP adresi doğru mu?)
- Seri monitörden hata mesajlarını kontrol edin

### Model tahmin yapamıyor
- İlk çalıştırmada model otomatik eğitilir, biraz bekleyin
- Sensör verisi olup olmadığını kontrol edin
- `ml_model.pkl` dosyasının oluşturulduğunu kontrol edin

## 📚 Teknolojiler

- **Backend**: FastAPI, SQLAlchemy, scikit-learn
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Donanım**: ESP32, Arduino IDE
- **ML**: RandomForestClassifier, scikit-learn
- **Veritabanı**: SQLite / PostgreSQL

## 📄 Lisans

Bu proje eğitim amaçlıdır.

## 👨‍💻 Geliştirici Notları

- Kodlar Türkçe açıklamalarla yazılmıştır
- Tüm endpoint'ler RESTful API standartlarına uygundur
- Modüler yapı sayesinde kolayca genişletilebilir
- Production için güvenlik önlemleri eklenmelidir

## 🎯 Gelecek Geliştirmeler

- [ ] Gerçek zamanlı WebSocket desteği
- [ ] Mobil uygulama entegrasyonu
- [ ] Çoklu cihaz desteği
- [ ] E-posta/SMS bildirimleri
- [ ] Gelişmiş ML modelleri (LSTM, vb.)
- [ ] Veri görselleştirme dashboard'u
- [ ] Kullanıcı kimlik doğrulama

---

**Sorularınız için:** Proje dokümantasyonunu kontrol edin veya issue açın.

