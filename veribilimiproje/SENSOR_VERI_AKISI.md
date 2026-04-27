# 💧 Sensör Veri Akışı ve Kaynakları

## 🔍 Şu Anda Frontend'de Görünen Veriler

### Veri Kaynağı: SQLite Veritabanı

Frontend'de görünen toprak nem verileri **veritabanından** geliyor, **sensörden değil**!

### Veri Akışı:

```
┌─────────────┐
│   Frontend  │
│  (Tarayıcı) │
└──────┬──────┘
       │
       │ GET /api/sensor/history
       ▼
┌─────────────┐
│   Backend   │
│   (FastAPI) │
└──────┬──────┘
       │
       │ SQL Query
       ▼
┌─────────────┐
│   SQLite    │
│  Database   │
│(sensor_data)│
└─────────────┘
```

### Şu Anda Veritabanında:

**2 adet TEST VERİSİ** var (manuel olarak eklenmiş):

1. **Kayıt ID: 1**
   - Nem: 45.5%
   - Ham Değer: 2048
   - Zaman: 2025-12-12 14:06:39
   - Cihaz: ESP32_001

2. **Kayıt ID: 2**
   - Nem: 52.3%
   - Ham Değer: 1800
   - Zaman: 2025-12-12 14:06:41
   - Cihaz: ESP32_001

### ⚠️ Önemli Notlar:

1. **Bu veriler gerçek sensörden GELMİYOR**
2. **Test amaçlı manuel eklenmiş veriler**
3. **Sensör bağlı olmadığı için yeni veri gelmiyor**
4. **Frontend sadece veritabanındaki mevcut verileri gösteriyor**

---

## 🔄 Gerçek Sensör Bağlandığında:

### Veri Akışı:

```
┌─────────┐
│  ESP32  │───WiFi───┐
│ Sensör  │          │
└─────────┘          │
                     │ POST /api/sensor
                     ▼
              ┌─────────────┐
              │   Backend   │
              │   (FastAPI) │
              └──────┬──────┘
                     │
                     │ INSERT INTO sensor_data
                     ▼
              ┌─────────────┐
              │   SQLite    │
              │  Database   │
              └──────┬──────┘
                     │
                     │ GET /api/sensor/history
                     ▼
              ┌─────────────┐
              │   Frontend  │
              │  (Tarayıcı) │
              └─────────────┘
```

### ESP32 Sensör Bağlantısı:

1. **ESP32** toprak nem sensöründen veri okur
2. **WiFi** üzerinden backend'e bağlanır
3. **POST** isteği ile veriyi gönderir: `/api/sensor`
4. **Backend** veriyi veritabanına kaydeder
5. **Frontend** otomatik olarak yeni veriyi çeker ve gösterir

---

## 📊 Frontend Kod Akışı:

### `frontend/app.js` - `loadSensorHistory()` Fonksiyonu:

```javascript
async function loadSensorHistory() {
    // 1. Backend API'yi çağır
    const response = await fetch(`${API_BASE_URL}/api/sensor/history?limit=50`);
    
    // 2. Verileri al
    const data = await response.json();
    
    // 3. Eğer veri varsa göster
    if (data.length > 0) {
        const latest = data[0];  // En son kayıt
        document.getElementById('moisturePercent').textContent = latest.moisture_percent;
        // ...
    } else {
        // 4. Veri yoksa "Henüz veri yok" göster
        tbody.innerHTML = '<tr><td colspan="5">Henüz veri yok</td></tr>';
    }
}
```

---

## 🧪 Test Verileri Nasıl Eklendi?

Daha önce PowerShell ile test verisi eklendi:

```powershell
$body = @{
    device_id='ESP32_001'
    moisture_percent=45.5
    raw_value=2048
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:8000/api/sensor `
    -Method POST -Body $body -ContentType 'application/json'
```

---

## ✅ Özet:

| Durum | Veri Kaynağı | Açıklama |
|-------|--------------|----------|
| **Şu An** | SQLite DB | Eski test verileri gösteriliyor |
| **Sensör Bağlı Değil** | - | Yeni veri gelmiyor |
| **Sensör Bağlı Olursa** | ESP32 → Backend → DB | Gerçek zamanlı veri akışı |

---

## 🔧 Sensör Bağlı Olmadığında Ne Olur?

1. **Frontend**: Veritabanındaki son verileri gösterir (eski test verileri)
2. **Yeni Veri**: Gelmez (ESP32 bağlı değil)
3. **Grafik**: Eski verilerle çizilir
4. **Tahmin**: Eski verilerle yapılır (doğru olmayabilir)

---

## 💡 Çözüm:

### Seçenek 1: ESP32 Sensörü Bağla
- Donanımı bağla
- WiFi ayarlarını yap
- Backend URL'ini ayarla
- Otomatik veri akışı başlar

### Seçenek 2: Manuel Test Verisi Ekle
- Backend API'ye POST isteği gönder
- Test verileri ekle
- Frontend otomatik güncellenir

### Seçenek 3: Simüle Edilmiş Veri Üret
- Backend'e otomatik test verisi üreten endpoint ekle
- Belirli aralıklarla rastgele veri üret




