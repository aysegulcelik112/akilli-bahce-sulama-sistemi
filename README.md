# 🌱 Akıllı Bahçe Sulama Sistemi



IoT sensörleri, hava durumu API'si ve Random Forest makine öğrenmesi 
modelini birleştiren uçtan uca akıllı sulama sistemi.

---



## 📋 Proje Özeti

Bu sistem; toprak nem sensöründen 5 saniyede bir veri toplayarak, 
hava durumu verileriyle birleştirip Random Forest modeli ile sulama 
tahmini yapan ve sonucu hem web arayüzünde hem ESP32 donanımında 
gösteren kapsamlı bir tarım otomasyon sistemidir.

**Model Doğruluğu: %72** (RandomForestClassifier, scikit-learn)

---

## 🏗️ Proje Yapısı
veribilimiproje/
├── hardware/          # ESP32 Arduino kodu
├── backend/           # Python FastAPI backend
│   ├── main.py
│   ├── models/        # Veritabanı modelleri
│   ├── routers/       # API endpoint'leri
│   ├── ml/            # ML modeli
│   └── requirements.txt
├── frontend/          # HTML + CSS + JS arayüzü
└── README.md
---

## 🚀 Kurulum

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API dokümantasyonu: http://localhost:8000/docs

### Frontend

Backend çalışırken tarayıcıda aç:
http://localhost:8000/app

### Donanım (ESP32)

`hardware/esp32.ino` dosyasında şunları güncelle:
```cpp
const char* ssid = "WIFI_ADINIZ";
const char* password = "WIFI_SIFRENIZ";
const char* backendUrl = "http://BILGISAYAR_IP:8000";
```

---

## 🤖 Makine Öğrenmesi

- **Algoritma:** RandomForestClassifier
- **Veri Seti:** Kaggle — toprak nemi, sıcaklık, hava nemi
- **Doğruluk:** %72
- **Girdi:** nem %, sıcaklık, hava nemi, yağış ihtimali
- **Çıktı:** Sulama gerekli / Sulama gereksiz

---

## 📡 API Endpoint'leri

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | `/api/sensor` | Sensör verisi gönder |
| GET | `/api/sensor/history` | Geçmiş sensör verileri |
| GET | `/api/weather/{city}` | Hava durumu |
| POST | `/api/predict` | ML tahmini yap |
| GET | `/api/control` | Sulama komutu al |

---

## 🛠️ Kullanılan Teknolojiler

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **ML:** scikit-learn, RandomForestClassifier
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **Donanım:** ESP32, Arduino IDE
- **API:** OpenWeatherMap

---

