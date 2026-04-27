# 📊 Veri Kaynakları ve Akışı

## 🌤️ Hava Durumu Verileri

### Kaynak: Open-Meteo API
- **URL**: `https://api.open-meteo.com/v1/forecast`
- **Ücretsiz**: Evet, API anahtarı gerektirmiyor
- **Gerçek Zamanlı**: Evet, canlı hava durumu verisi

### Veri Akışı:
```
1. Frontend → Backend API çağrısı (/api/weather/{city})
2. Backend → Şehir adını koordinatlara çevirir
3. Backend → Open-Meteo API'ye istek gönderir
4. Open-Meteo → Gerçek hava durumu verisi döner
5. Backend → Veriyi işler ve frontend'e gönderir
```

### Alınan Veriler:
- **Sıcaklık** (`temperature_2m`): 2 metre yükseklikteki sıcaklık (°C)
- **Nem** (`relative_humidity_2m`): Bağıl nem (%)
- **Yağış** (`precipitation`): Saatlik yağış miktarı (mm)
- **Hava Kodu** (`weather_code`): WMO hava durumu kodu

### Şehir Koordinatları (Kod İçinde Tanımlı):
```python
Istanbul: (41.0082, 28.9784)
Ankara: (39.9334, 32.8597)
Izmir: (38.4237, 27.1428)
Antalya: (36.8969, 30.7133)
Bursa: (40.1826, 29.0665)
```

### Yağış İhtimali Hesaplama:
- Eğer yağış > 0: `yağış_miktarı * 30` (max 100%)
- Eğer yağış = 0: Hava koduna göre:
  - Kod 51-67 (yağmur): %80
  - Kod 80-99 (fırtına): %90
  - Kod 45-48 (sis): %20
  - Diğer: %10

### Yedek Sistem:
- API erişilemezse → Simüle edilmiş rastgele veri döndürülür
- Hata durumunda → Varsayılan değerler (20°C, %50 nem)

---

## 💧 Sensör Verileri

### Kaynak: Veritabanı (SQLite)
- **Dosya**: `backend/smart_garden.db`
- **Tablo**: `sensor_data`
- **Kaynak**: ESP32 donanımından gelen veriler

### Veri Akışı:
```
1. ESP32 → Toprak nem sensöründen okur
2. ESP32 → Backend'e POST isteği gönderir (/api/sensor)
3. Backend → Veriyi veritabanına kaydeder
4. Frontend → Backend'den GET isteği yapar (/api/sensor/history)
5. Backend → Veritabanından verileri çeker ve döner
```

### Alınan Veriler:
- `device_id`: Cihaz kimliği (örn: "ESP32_001")
- `moisture_percent`: Nem yüzdesi (0-100)
- `raw_value`: Ham ADC değeri (0-4095)
- `timestamp`: Zaman damgası

---

## 🤖 AI Tahmin Verileri

### Kaynak: RandomForest Machine Learning Modeli
- **Model**: RandomForestClassifier (scikit-learn)
- **Eğitim**: Sentetik veri ile otomatik eğitilir
- **Dosya**: `backend/ml_model.pkl` (otomatik oluşturulur)

### Veri Akışı:
```
1. Frontend/ESP32 → Tahmin isteği gönderir (/api/predict)
2. Backend → Son sensör verisini alır
3. Backend → Hava durumu verisini alır (Open-Meteo)
4. Backend → Son 10 nem ortalamasını hesaplar
5. Backend → Son 5 tahmin ortalamasını alır
6. Backend → ML modeline gönderir
7. Model → Tahmin yapar (0 veya 1)
8. Backend → Tahmini veritabanına kaydeder
9. Backend → Sonucu döner
```

### Model Girdileri:
1. Nem yüzdesi (mevcut)
2. Sıcaklık (hava durumu API'den)
3. Hava nemi (hava durumu API'den)
4. Yağış ihtimali (hava durumu API'den)
5. Son 10 nem ortalaması (veritabanından)
6. Son 5 tahmin ortalaması (veritabanından)

### Model Çıktısı:
- **0**: Sulama gerekmez
- **1**: Sulama gerekli
- **Güvenilirlik**: 0-1 arası skor

---

## 📈 Veri İşleme ve Cache

### Cache Sistemi:
- **Hava Durumu**: 5 dakika cache süresi
- **Tablo**: `weather_cache` (SQLite)
- **Amaç**: API çağrılarını azaltmak

### Veri İşleme:
- Sensör verileri → Ortalama hesaplama
- Tahmin geçmişi → Trend analizi
- Hava durumu → Koordinat dönüşümü

---

## 🔄 Veri Akış Diyagramı

```
┌─────────┐
│  ESP32  │───Sensör Verisi───┐
└─────────┘                    │
                               ▼
                        ┌──────────────┐
                        │   Backend    │
                        │   (FastAPI)  │
                        └──────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   SQLite     │      │ Open-Meteo   │      │  ML Model    │
│  Database    │      │     API      │      │ (RandomForest│
└──────────────┘      └──────────────┘      └──────────────┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │   Frontend   │
                        │  (HTML/JS)   │
                        └──────────────┘
```

---

## 📝 Özet

| Veri Tipi | Kaynak | Gerçek Zamanlı | API Anahtarı |
|-----------|--------|----------------|--------------|
| Hava Durumu | Open-Meteo API | ✅ Evet | ❌ Gerekmez |
| Sensör Verisi | SQLite DB | ✅ Evet | ❌ Gerekmez |
| AI Tahmin | ML Modeli | ✅ Evet | ❌ Gerekmez |

---

## 🔍 Test Etmek İçin

### Hava Durumu API'sini Test Et:
```bash
curl "https://api.open-meteo.com/v1/forecast?latitude=41.0082&longitude=28.9784&current=temperature_2m,relative_humidity_2m,precipitation,weather_code&timezone=Europe/Istanbul"
```

### Backend API'sini Test Et:
```bash
curl http://localhost:8000/api/weather/Istanbul
```

### Sensör Verilerini Görüntüle:
```bash
curl http://localhost:8000/api/sensor/history
```




