# 🤖 Modelleme ve Karar Ağaçları Dokümantasyonu

Bu dokümantasyon, projedeki makine öğrenmesi modellemesi ve karar ağaçları kullanımını açıklar.

---

## 📁 İlgili Dosyalar

### 1. **Ana Model Dosyası**
**📄 `backend/ml/model.py`**
- **Amaç**: RandomForestClassifier modelinin tanımlandığı ve eğitildiği ana dosya
- **İçerik**:
  - `IrrigationPredictor` sınıfı
  - Sentetik veri üretimi (`generate_synthetic_data`)
  - Model eğitimi (`train`)
  - Tahmin yapma (`predict`)
  - Model kaydetme/yükleme (`save_model`, `load_model`)

### 2. **Tahmin API Endpoint'i**
**📄 `backend/routers/predict.py`**
- **Amaç**: Frontend'den gelen tahmin isteklerini işler
- **Endpoint**: `POST /api/predict`
- **İşlev**: ML modelini kullanarak sulama tahmini yapar ve sonucu veritabanına kaydeder

### 3. **Kontrol API Endpoint'i**
**📄 `backend/routers/control.py`**
- **Amaç**: ESP32 donanımından gelen kontrol isteklerini işler
- **Endpoint**: `GET /api/control`
- **İşlev**: ML modelini kullanarak pompa açma/kapama kararı verir

---

## 🌳 RandomForest Model Detayları

### Model Tipi
```python
RandomForestClassifier(
    n_estimators=100,      # 100 karar ağacı
    max_depth=10,          # Maksimum derinlik: 10
    random_state=42,       # Tekrarlanabilirlik için seed
    n_jobs=-1              # Tüm CPU çekirdeklerini kullan
)
```

### Model Özellikleri (Features)
Model **6 özellik** kullanır:

1. **`moisture_percent`** (Nem yüzdesi)
   - Aralık: 0-100
   - Kaynak: Sensör verisi

2. **`temperature`** (Sıcaklık)
   - Aralık: 5-40°C
   - Kaynak: Hava durumu API'si

3. **`humidity`** (Hava nemi)
   - Aralık: 20-100%
   - Kaynak: Hava durumu API'si

4. **`rain_probability`** (Yağış ihtimali)
   - Aralık: 0-100%
   - Kaynak: Hava durumu API'si

5. **`avg_moisture_10`** (Son 10 nem ortalaması)
   - Aralık: 0-100
   - Kaynak: Veritabanından hesaplanır

6. **`avg_prediction_5`** (Son 5 tahmin ortalaması)
   - Aralık: 0-1
   - Kaynak: Veritabanından hesaplanır

### Model Çıktısı
- **0**: Sulama gerekmez
- **1**: Sulama gerekli
- **Confidence**: 0-1 arası güvenilirlik skoru

---

## 🔄 Model Kullanım Akışı

### 1. Tahmin İsteği (Frontend)
```
Frontend → POST /api/predict
         ↓
backend/routers/predict.py
         ↓
ML Model (backend/ml/model.py)
         ↓
Veritabanına kayıt
         ↓
Sonuç döndürülür
```

### 2. Kontrol İsteği (ESP32)
```
ESP32 → GET /api/control?device_id=ESP32_001
      ↓
backend/routers/control.py
      ↓
ML Model (backend/ml/model.py)
      ↓
Pompa açma/kapama kararı
      ↓
Sonuç döndürülür
```

---

## 📊 Model Eğitimi

### Sentetik Veri Üretimi
Model, gerçek veri olmadığında **2000 örnek** sentetik veri üretir.

### Eğitim Kuralları
```python
# Sulama gerekli durumları:
1. Nem < 30% VE Sıcaklık > 25°C VE Yağış ihtimali < 30%
2. Nem < 20% (çok düşük nem)

# Sulama gerekmez durumları:
1. Nem > 60% VE Yağış ihtimali > 50%
2. Diğer durumlar
```

### Veri Bölme
- **Eğitim**: %80 (1600 örnek)
- **Test**: %20 (400 örnek)

### Model Performansı
- Model eğitildikten sonra test doğruluğu gösterilir
- Model dosyası `ml_model.pkl` olarak kaydedilir

---

## 💾 Model Dosyası

### Kayıt Konumu
- **Dosya**: `backend/ml_model.pkl`
- **Format**: Pickle (Python binary)
- **İçerik**: Eğitilmiş RandomForestClassifier modeli

### Model Yükleme
- İlk kullanımda model otomatik eğitilir
- Sonraki kullanımlarda kaydedilmiş model yüklenir
- Model yoksa yeniden eğitilir

---

## 🔍 Kod Örnekleri

### Model Kullanımı (predict.py)
```python
from ..ml.model import get_predictor

# Model instance'ını al
predictor = get_predictor()

# Özellikleri hazırla
features = {
    'moisture_percent': moisture_percent,
    'temperature': weather_data['temperature'],
    'humidity': weather_data['humidity'],
    'rain_probability': weather_data['rain_probability'],
    'avg_moisture_10': avg_moisture_10,
    'avg_prediction_5': avg_prediction_5
}

# Tahmin yap
prediction, confidence = predictor.predict(features)
```

### Model Eğitimi (model.py)
```python
# RandomForest modeli oluştur
self.model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)

# Modeli eğit
self.model.fit(X_train, y_train)

# Test doğruluğu
accuracy = self.model.score(X_test, y_test)
```

---

## 📈 Model İyileştirme Önerileri

### 1. Gerçek Veri Kullanımı
- Sentetik veri yerine gerçek sensör verileri kullanılmalı
- Daha fazla veri toplandıkça model yeniden eğitilmeli

### 2. Hyperparameter Tuning
- `n_estimators`: 100 → 200-500
- `max_depth`: 10 → GridSearch ile optimize edilmeli
- `min_samples_split`, `min_samples_leaf` parametreleri eklenebilir

### 3. Feature Engineering
- Mevsim bilgisi eklenebilir
- Gece/gündüz ayrımı yapılabilir
- Bitki türü bilgisi eklenebilir

### 4. Model Değerlendirme
- Confusion Matrix
- Precision, Recall, F1-Score
- ROC Curve
- Cross-validation

### 5. Alternatif Modeller
- XGBoost
- LightGBM
- Neural Networks
- Ensemble Methods

---

## 🛠️ Model Geliştirme

### Yeni Model Ekleme
1. `backend/ml/model.py` dosyasına yeni model sınıfı ekle
2. `get_predictor()` fonksiyonunu güncelle
3. API endpoint'lerinde kullanımını test et

### Model Versiyonlama
- Model dosyasına versiyon numarası ekle
- Eski modelleri yedekle
- Model performansını karşılaştır

---

## 📚 İlgili Kütüphaneler

```python
# backend/requirements.txt
scikit-learn>=1.0.0  # RandomForestClassifier için
numpy>=1.21.0        # Veri işleme için
```

---

## 🔗 İlgili Dosyalar Özeti

| Dosya | Amaç | Model Kullanımı |
|-------|------|-----------------|
| `backend/ml/model.py` | Model tanımı ve eğitimi | ✅ Ana model |
| `backend/routers/predict.py` | Tahmin API | ✅ Model çağrısı |
| `backend/routers/control.py` | Kontrol API | ✅ Model çağrısı |
| `backend/models/sensor.py` | Veri hazırlama | ⚠️ Veri toplama |
| `backend/models/database.py` | Veritabanı | ⚠️ Veri saklama |

---

**Son Güncelleme**: 2024
**Model Versiyonu**: 1.0.0
**Model Tipi**: RandomForestClassifier (100 ağaç)



