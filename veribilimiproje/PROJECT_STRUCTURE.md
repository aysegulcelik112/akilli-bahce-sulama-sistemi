# 📁 Proje Yapısı Detayları

## Klasör Yapısı

```
veribilimiproje/
│
├── hardware/                    # ESP32 Donanım Kodu
│   └── esp32.ino               # Arduino IDE ile derlenir
│
├── backend/                     # Python FastAPI Backend
│   ├── __init__.py
│   ├── main.py                 # Ana FastAPI uygulaması
│   ├── run.py                  # Başlatma scripti
│   ├── test_api.py             # API test scripti
│   ├── requirements.txt       # Python bağımlılıkları
│   │
│   ├── models/                 # Veritabanı Modelleri
│   │   ├── __init__.py
│   │   ├── database.py        # SQLAlchemy modelleri ve DB bağlantısı
│   │   └── sensor.py           # Sensör verisi işleme fonksiyonları
│   │
│   ├── routers/                # API Router'ları
│   │   ├── __init__.py
│   │   ├── sensor.py          # /api/sensor endpoint'leri
│   │   ├── weather.py          # /api/weather endpoint'leri
│   │   ├── predict.py          # /api/predict endpoint'leri
│   │   └── control.py          # /api/control endpoint'leri
│   │
│   └── ml/                     # Makine Öğrenmesi
│       ├── __init__.py
│       └── model.py            # RandomForest tahmin modeli
│
├── frontend/                   # Web Arayüzü
│   ├── index.html             # Ana HTML sayfası
│   ├── styles.css             # CSS stilleri
│   └── app.js                 # JavaScript mantığı
│
├── README.md                   # Ana dokümantasyon
├── PROJECT_STRUCTURE.md        # Bu dosya
└── .gitignore                  # Git ignore kuralları
```

## Dosya Açıklamaları

### Hardware (Donanım)

#### `hardware/esp32.ino`
- ESP32 mikrodenetleyici için Arduino kodu
- Toprak nem sensöründen veri okur
- WiFi üzerinden backend'e bağlanır
- Backend'den gelen komutlara göre pompayı kontrol eder
- LED'lerle durum gösterir

**Ana Fonksiyonlar:**
- `readSoilMoisture()`: Sensörden nem okur
- `sendSensorData()`: Backend'e veri gönderir
- `getControlCommand()`: Backend'den kontrol komutu alır
- `controlPump()`: Pompayı açar/kapatır
- `updateLEDStatus()`: LED durumunu günceller

### Backend

#### `backend/main.py`
- FastAPI uygulamasının ana dosyası
- Router'ları birleştirir
- CORS ayarlarını yapar
- Veritabanını başlatır

#### `backend/models/database.py`
- SQLAlchemy modelleri:
  - `SensorData`: Sensör verileri tablosu
  - `Prediction`: AI tahmin sonuçları tablosu
  - `WeatherCache`: Hava durumu cache tablosu
- Veritabanı bağlantı yönetimi

#### `backend/models/sensor.py`
- Sensör verisi CRUD işlemleri
- İstatistik hesaplama fonksiyonları

#### `backend/routers/sensor.py`
- `POST /api/sensor`: Sensör verisi kaydet
- `GET /api/sensor/history`: Sensör geçmişi getir

#### `backend/routers/weather.py`
- `GET /api/weather/{city}`: Hava durumu bilgisi getir
- OpenWeatherMap API entegrasyonu
- Cache mekanizması (5 dakika)

#### `backend/routers/predict.py`
- `POST /api/predict`: Yeni tahmin yap
- `GET /api/predict/history`: Tahmin geçmişi getir
- ML modelini çağırır ve sonuçları kaydeder

#### `backend/routers/control.py`
- `GET /api/control`: Donanım için kontrol komutu
- Son tahmine göre sulama kararı verir
- Donanım tarafından düzenli olarak çağrılır

#### `backend/ml/model.py`
- `IrrigationPredictor` sınıfı
- RandomForestClassifier modeli
- Sentetik veri üretimi (eğitim için)
- Model kaydetme/yükleme

### Frontend

#### `frontend/index.html`
- Ana HTML yapısı
- Panel bileşenleri:
  - Hava durumu paneli
  - Toprak nem paneli
  - AI tahmin paneli
  - İstatistikler paneli
  - Veri tabloları

#### `frontend/styles.css`
- Modern, responsive CSS tasarımı
- Gradient arka planlar
- Hover efektleri
- Mobil uyumlu

#### `frontend/app.js`
- Backend API'leri ile iletişim
- Chart.js ile grafik oluşturma
- Otomatik veri yenileme
- Event handling

## Veri Akışı

### 1. Sensör Verisi Akışı
```
ESP32 → POST /api/sensor → Database
```

### 2. Tahmin Akışı
```
Frontend/ESP32 → POST /api/predict → 
  → Son sensör verisi al
  → Hava durumu al
  → ML modeli çağır
  → Tahmini kaydet
  → Sonuç döndür
```

### 3. Kontrol Akışı
```
ESP32 → GET /api/control →
  → Son sensör verisi kontrol et
  → Son tahmini kontrol et (veya yeni tahmin yap)
  → Sulama kararı ver
  → Komut döndür
```

## Veritabanı Şeması

### sensor_data
- `id`: Primary key
- `device_id`: Cihaz kimliği
- `moisture_percent`: Nem yüzdesi
- `raw_value`: Ham sensör değeri
- `timestamp`: Zaman damgası

### predictions
- `id`: Primary key
- `device_id`: Cihaz kimliği
- `moisture_percent`: Nem yüzdesi
- `temperature`: Sıcaklık
- `humidity`: Hava nemi
- `rain_probability`: Yağış ihtimali
- `avg_moisture_10`: Son 10 nem ortalaması
- `prediction`: Tahmin (bool)
- `confidence`: Güvenilirlik
- `timestamp`: Zaman damgası

### weather_cache
- `id`: Primary key
- `city`: Şehir adı (unique)
- `temperature`: Sıcaklık
- `humidity`: Hava nemi
- `rain_probability`: Yağış ihtimali
- `description`: Hava durumu açıklaması
- `timestamp`: Zaman damgası

## API Endpoint Özeti

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| GET | `/` | Ana sayfa bilgisi |
| GET | `/health` | Sağlık kontrolü |
| POST | `/api/sensor` | Sensör verisi gönder |
| GET | `/api/sensor/history` | Sensör geçmişi |
| GET | `/api/weather/{city}` | Hava durumu |
| POST | `/api/predict` | Yeni tahmin yap |
| GET | `/api/predict/history` | Tahmin geçmişi |
| GET | `/api/control` | Kontrol komutu |

## Bağımlılıklar

### Backend
- fastapi: Web framework
- uvicorn: ASGI server
- sqlalchemy: ORM
- scikit-learn: ML kütüphanesi
- requests: HTTP istekleri
- pydantic: Veri validasyonu

### Frontend
- Chart.js: Grafik kütüphanesi (CDN)

### Hardware
- WiFi: ESP32 built-in
- HTTPClient: ESP32 built-in
- ArduinoJson: JSON işleme

## Güvenlik Notları

⚠️ **Production için:**
- CORS ayarlarını kısıtlayın
- API anahtarlarını environment variable'larda saklayın
- HTTPS kullanın
- Kullanıcı kimlik doğrulama ekleyin
- Rate limiting ekleyin
- SQL injection koruması (SQLAlchemy zaten koruyor)




