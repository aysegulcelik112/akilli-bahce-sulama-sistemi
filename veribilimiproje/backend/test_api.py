"""
API Test Scripti
Backend API'lerini test etmek için kullanılır
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"


def test_health():
    """Health check testi"""
    print("🔍 Health check testi...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()


def test_sensor_data():
    """Sensör verisi gönderme testi"""
    print("📡 Sensör verisi gönderme testi...")
    data = {
        "device_id": "ESP32_001",
        "moisture_percent": 45.5,
        "raw_value": 2048
    }
    response = requests.post(f"{BASE_URL}/api/sensor", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()


def test_sensor_history():
    """Sensör geçmişi testi"""
    print("📊 Sensör geçmişi testi...")
    response = requests.get(f"{BASE_URL}/api/sensor/history?limit=10")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Kayıt sayısı: {len(data)}")
    if data:
        print(f"Son kayıt: {data[0]}")
    print()


def test_weather():
    """Hava durumu testi"""
    print("🌤️ Hava durumu testi...")
    city = "Istanbul"
    response = requests.get(f"{BASE_URL}/api/weather/{city}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Şehir: {data['city']}")
        print(f"Sıcaklık: {data['temperature']}°C")
        print(f"Nem: {data['humidity']}%")
        print(f"Yağış İhtimali: {data['rain_probability']}%")
    else:
        print(f"Error: {response.text}")
    print()


def test_prediction():
    """Tahmin testi"""
    print("🤖 AI Tahmin testi...")
    data = {
        "device_id": "ESP32_001",
        "city": "Istanbul"
    }
    response = requests.post(f"{BASE_URL}/api/predict", json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        pred_data = response.json()
        print(f"Tahmin: {'Sulama Gerekli' if pred_data['prediction'] else 'Gerekmez'}")
        print(f"Güvenilirlik: {pred_data['confidence']*100:.1f}%")
        print(f"Nem: {pred_data['moisture_percent']}%")
    else:
        print(f"Error: {response.text}")
    print()


def test_prediction_history():
    """Tahmin geçmişi testi"""
    print("📈 Tahmin geçmişi testi...")
    response = requests.get(f"{BASE_URL}/api/predict/history?limit=10")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Kayıt sayısı: {len(data)}")
    if data:
        print(f"Son tahmin: {data[0]}")
    print()


def test_control():
    """Kontrol komutu testi"""
    print("🎛️ Kontrol komutu testi...")
    response = requests.get(f"{BASE_URL}/api/control?device_id=ESP32_001&city=Istanbul")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Sulama Gerekli: {data['should_irrigate']}")
        print(f"Durum: {data['status']}")
        print(f"Mesaj: {data['message']}")
    else:
        print(f"Error: {response.text}")
    print()


def main():
    """Tüm testleri çalıştır"""
    print("=" * 50)
    print("Akıllı Bahçe Sulama Sistemi - API Test Scripti")
    print("=" * 50)
    print()
    
    try:
        test_health()
        test_sensor_data()
        test_sensor_history()
        test_weather()
        test_prediction()
        test_prediction_history()
        test_control()
        
        print("=" * 50)
        print("✅ Tüm testler tamamlandı!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("❌ Hata: Backend'e bağlanılamadı!")
        print("Backend'in çalıştığından emin olun: uvicorn main:app --reload")
    except Exception as e:
        print(f"❌ Hata: {e}")


if __name__ == "__main__":
    main()




