"""
Test script: Donanımdan veri simülasyonu
Bu script donanım olmadan test verisi göndermek için kullanılabilir
"""

import requests
import time
import random
import json

API_BASE_URL = "http://localhost:8000"

def send_test_sensor_data(device_id="ESP32_001", moisture_percent=None, raw_value=None):
    """Test sensör verisi gönder"""
    if moisture_percent is None:
        moisture_percent = random.uniform(20, 80)  # 20-80% arası rastgele nem
    
    if raw_value is None:
        raw_value = random.randint(1000, 4000)  # Rastgele ham değer
    
    data = {
        "device_id": device_id,
        "moisture_percent": round(moisture_percent, 1),
        "raw_value": raw_value
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/api/sensor", json=data)
        if response.status_code == 200:
            print(f"[OK] Veri gonderildi: Nem={moisture_percent:.1f}%, Raw={raw_value}")
            return response.json()
        else:
            print(f"[HATA] {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"[HATA] Baglanti hatasi: {e}")
        return None

def get_sensor_history(limit=10):
    """Sensör geçmişini al"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/sensor/history?limit={limit}")
        if response.status_code == 200:
            return response.json()
        else:
            print(f"[HATA] {response.status_code}")
            return []
    except Exception as e:
        print(f"[HATA] Baglanti hatasi: {e}")
        return []

if __name__ == "__main__":
    print("=" * 50)
    print("TEST SENSÖR VERİSİ GÖNDERME")
    print("=" * 50)
    print()
    
    # 5 adet test verisi gönder
    print("5 adet test verisi gönderiliyor...")
    for i in range(5):
        send_test_sensor_data()
        time.sleep(1)
    
    print()
    print("Sensör geçmişi kontrol ediliyor...")
    history = get_sensor_history(limit=10)
    
    if history:
        print(f"[OK] {len(history)} kayit bulundu:")
        for item in history[:5]:
            print(f"  - ID: {item['id']}, Nem: {item['moisture_percent']}%, Cihaz: {item['device_id']}")
    else:
        print("[HATA] Hic veri bulunamadi!")
    
    print()
    print("=" * 50)
    print("Test tamamlandı!")
    print("Web sitesinde http://localhost:8080 adresine gidin")
    print("ve 'Yenile' butonuna tıklayın")
    print("=" * 50)

