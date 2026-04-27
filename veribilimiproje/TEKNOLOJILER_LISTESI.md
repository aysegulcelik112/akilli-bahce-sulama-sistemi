# 📚 Projede Kullanılan Teknolojiler ve Kütüphaneler

Bu dokümanda projede kullanılan tüm teknolojiler, kütüphaneler ve araçlar detaylı olarak listelenmiştir.

---

## 🎯 PROJE GENEL BAKIŞ

**Proje Adı:** Akıllı Bahçe Sulama Sistemi  
**Mimari:** Full-Stack (Backend + Frontend + Hardware + AI)  
**Dil:** Python (Backend), JavaScript (Frontend), C++ (Hardware)

---

## 🔧 BACKEND TEKNOLOJİLERİ

### **Web Framework**
- **FastAPI** (v0.104+)
  - Modern, hızlı Python web framework
  - Otomatik API dokümantasyonu (Swagger/OpenAPI)
  - Async/await desteği
  - Type hints ile veri doğrulama

### **Veritabanı ve ORM**
- **SQLAlchemy** (v2.0+)
  - Python ORM (Object-Relational Mapping)
  - Veritabanı bağımsız çalışma
  - Model tanımlamaları ve sorgular

- **SQLite**
  - Hafif, dosya tabanlı veritabanı
  - Geliştirme ve test için kullanıldı
  - Production için PostgreSQL'e geçilebilir

### **Veri Doğrulama ve Serialization**
- **Pydantic** (FastAPI ile birlikte)
  - Veri modelleri ve validasyon
  - Request/Response şemaları
  - Otomatik veri dönüşümü

### **HTTP ve API İletişimi**
- **Uvicorn**
  - ASGI web server
  - FastAPI uygulamasını çalıştırır
  - Hot reload desteği

- **HTTPClient** (requests kütüphanesi)
  - Dış API'lere istek gönderme
  - Hava durumu API'si entegrasyonu

### **CORS (Cross-Origin Resource Sharing)**
- **CORSMiddleware** (FastAPI)
  - Frontend-backend iletişimi için
  - Cross-origin isteklerini yönetir

---

## 🤖 MAKİNE ÖĞRENMESİ (ML) TEKNOLOJİLERİ

### **ML Framework ve Kütüphaneler**
- **scikit-learn** (sklearn)
  - Python makine öğrenmesi kütüphanesi
  - Model eğitimi ve tahmin

### **ML Algoritması**
- **RandomForestClassifier**
  - Ensemble learning algoritması
  - Karar ağaçları (Decision Trees) koleksiyonu
  - Sınıflandırma problemi için kullanıldı
  - Sulama gerekli/gereksiz tahmini

### **Model Eğitimi**
- **train_test_split** (sklearn)
  - Veri setini eğitim ve test olarak ayırma
  - %80 eğitim, %20 test

### **Veri İşleme**
- **NumPy** (numpy)
  - Sayısal hesaplamalar
  - Array işlemleri
  - ML modeli için veri hazırlama

### **Model Kaydetme/Yükleme**
- **Pickle**
  - Python nesnelerini serialize etme
  - Eğitilmiş modeli dosyaya kaydetme (.pkl)
  - Model persistence

### **ML Model Özellikleri**
- **Girdi Özellikleri (6 adet):**
  1. Nem yüzdesi (moisture_percent)
  2. Sıcaklık (temperature)
  3. Hava nemi (humidity)
  4. Yağış ihtimali (rain_probability)
  5. Son 10 nem ortalaması (avg_moisture_10)
  6. Son 5 tahmin ortalaması (avg_prediction_5)

- **Çıktı:**
  - Binary classification: Sulama gerekli (True/False)
  - Güvenilirlik skoru (0-1 arası)

---

## 🌐 FRONTEND TEKNOLOJİLERİ

### **Temel Teknolojiler**
- **HTML5**
  - Sayfa yapısı ve içerik
  - Semantic HTML elementleri

- **CSS3**
  - Stil ve tasarım
  - Responsive design
  - Flexbox layout
  - Modern UI/UX

- **JavaScript (ES6+)**
  - Vanilla JavaScript (framework yok)
  - Async/await ile asenkron işlemler
  - Fetch API ile HTTP istekleri
  - DOM manipülasyonu

### **Harici Kütüphaneler (CDN)**
- **Chart.js** (v3.x)
  - Grafik ve görselleştirme kütüphanesi
  - Line chart (çizgi grafik)
  - Toprak nem verilerini görselleştirme
  - Responsive ve interaktif grafikler

- **jsPDF** (v2.5.1)
  - PDF oluşturma kütüphanesi
  - Raporları PDF olarak indirme
  - Türkçe karakter desteği (özel encoding)

### **API İletişimi**
- **Fetch API**
  - RESTful API çağrıları
  - GET, POST istekleri
  - JSON veri işleme
  - Error handling

---

## 🔌 HARDWARE (DONANIM) TEKNOLOJİLERİ

### **Mikrodenetleyici**
- **ESP32**
  - WiFi ve Bluetooth desteği
  - Analog ve dijital pinler
  - Düşük güç tüketimi

### **Geliştirme Ortamı**
- **Arduino IDE**
  - ESP32 kod geliştirme
  - Kod derleme ve yükleme

### **Arduino Kütüphaneleri**
- **WiFi** (ESP32 built-in)
  - WiFi bağlantısı
  - Ağ iletişimi

- **HTTPClient** (ESP32 built-in)
  - HTTP istekleri gönderme
  - RESTful API çağrıları
  - Backend ile iletişim

- **ArduinoJson**
  - JSON veri işleme
  - Request/Response parsing
  - Veri serialization

### **Donanım Bileşenleri**
- **Toprak Nem Sensörü** (Analog)
  - Nem ölçümü
  - Analog sinyal çıkışı

- **Rele Modülü**
  - Su pompası kontrolü
  - Dijital kontrol

- **LED'ler** (3 adet)
  - Durum göstergeleri
  - Yeşil: Sistem hazır
  - Sarı: Veri gönderiliyor
  - Kırmızı: Hata durumu

---

## 🌦️ DIŞ API'LER

### **Hava Durumu API**
- **Open-Meteo API**
  - Ücretsiz hava durumu servisi
  - API anahtarı gerektirmez
  - Şehir bazlı hava durumu bilgisi
  - Sıcaklık, nem, yağış ihtimali

---

## 🗄️ VERİTABANI YAPISI

### **Tablo: sensor_data**
- `id` (Integer, Primary Key)
- `device_id` (String, Indexed)
- `moisture_percent` (Float)
- `raw_value` (Integer)
- `timestamp` (DateTime, Indexed)

### **Tablo: predictions**
- `id` (Integer, Primary Key)
- `device_id` (String, Indexed)
- `prediction` (Boolean)
- `confidence` (Float)
- `moisture_percent` (Float)
- `temperature` (Float)
- `humidity` (Float)
- `rain_probability` (Float)
- `timestamp` (DateTime, Indexed)

---

## 📦 PYTHON BAĞIMLILIKLARI (requirements.txt)

```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
requests>=2.31.0
numpy>=1.24.0
scikit-learn>=1.3.0
```

---

## 🛠️ GELİŞTİRME ARAÇLARI

### **Python**
- Python 3.8+ (Type hints desteği için)
- Virtual Environment (venv)
- pip (Paket yöneticisi)

### **Version Control**
- Git (Proje versiyon kontrolü)

### **Test Araçları**
- Python unittest (test_api.py)
- Manuel test scriptleri

---

## 🏗️ MİMARİ YAPISI

### **Backend Mimarisi**
- **MVC Pattern** (Model-View-Controller benzeri)
  - Models: Veritabanı modelleri
  - Routers: API endpoint'leri
  - ML: Makine öğrenmesi modülü

- **RESTful API**
  - GET: Veri okuma
  - POST: Veri gönderme
  - Standart HTTP status kodları

### **Frontend Mimarisi**
- **Vanilla JavaScript**
  - Framework bağımlılığı yok
  - Modüler fonksiyon yapısı
  - Event-driven programming

### **ML Mimarisi**
- **Singleton Pattern**
  - Tek model instance'ı
  - Model persistence
  - Lazy loading

---

## 🔐 GÜVENLİK VE DOĞRULAMA

### **Backend Güvenlik**
- **Pydantic Validation**
  - Veri tipi kontrolü
  - Aralık kontrolü (0-100 nem)
  - Boş değer kontrolü

- **CORS Middleware**
  - Cross-origin istek kontrolü
  - Güvenlik başlıkları

### **Frontend Güvenlik**
- **Input Validation**
  - Kullanıcı girdisi kontrolü
  - Hata yakalama (try-catch)
  - Güvenli veri işleme

---

## 📊 VERİ AKIŞI

1. **Hardware → Backend**
   - ESP32 → HTTP POST → `/api/sensor`
   - JSON formatında veri gönderimi

2. **Backend → Database**
   - SQLAlchemy ORM ile kayıt
   - Timestamp otomatik ekleme

3. **Backend → ML Model**
   - Veri hazırlama
   - Model tahmini
   - Sonuç kaydetme

4. **Backend → Frontend**
   - RESTful API çağrıları
   - JSON response
   - Real-time güncelleme (5 saniye interval)

5. **Frontend → Visualization**
   - Chart.js ile grafik
   - Tablo gösterimi
   - PDF rapor oluşturma

---

## 🎓 ÖĞRENİLEN KAVRAMLAR

### **Backend**
- RESTful API tasarımı
- ORM kullanımı
- Async/await programlama
- Middleware yapısı
- Error handling

### **Machine Learning**
- Supervised learning
- Classification problemi
- Ensemble methods
- Feature engineering
- Model evaluation
- Model persistence

### **Frontend**
- DOM manipulation
- Asynchronous JavaScript
- API integration
- Data visualization
- PDF generation

### **Hardware**
- IoT (Internet of Things)
- Sensor integration
- HTTP communication
- Real-time data collection

---

## 📈 PERFORMANS VE OPTİMİZASYON

- **Backend:** Async/await ile non-blocking I/O
- **Database:** Indexed columns (device_id, timestamp)
- **Frontend:** 5 saniye otomatik yenileme
- **ML:** Model caching (pickle)
- **API:** Response caching (isteğe bağlı)

---

## 🔄 ENTEGRASYON NOKTALARI

1. **Hardware ↔ Backend**
   - HTTP REST API
   - JSON data format

2. **Backend ↔ Database**
   - SQLAlchemy ORM
   - SQLite/PostgreSQL

3. **Backend ↔ ML Model**
   - Python pickle
   - Model file (.pkl)

4. **Backend ↔ External API**
   - HTTP requests
   - JSON parsing

5. **Frontend ↔ Backend**
   - Fetch API
   - RESTful endpoints
   - CORS enabled

---

## 📝 ÖZET

Bu proje, modern web teknolojileri, makine öğrenmesi, IoT ve veri görselleştirme konularını birleştiren kapsamlı bir sistemdir. FastAPI ile RESTful API, scikit-learn ile ML modeli, Chart.js ile görselleştirme ve ESP32 ile donanım entegrasyonu gerçekleştirilmiştir.

**Toplam Teknoloji Sayısı:** ~25+ teknoloji/kütüphane  
**Ana Kategoriler:** Backend, Frontend, ML, Hardware, Database, API

---

*Son Güncelleme: 2024*


