"""
Hava durumu API endpoint'leri
Open-Meteo API kullanılıyor (ücretsiz, API anahtarı gerektirmiyor)
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import os
import requests
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

try:
    from ..models.database import get_db, WeatherCache
except ImportError:
    from models.database import get_db, WeatherCache

router = APIRouter(prefix="/api/weather", tags=["weather"])

# Open-Meteo API - Ücretsiz, API anahtarı gerektirmiyor, güvenilir
WEATHER_API_BASE_URL = "https://api.open-meteo.com/v1/forecast"


class WeatherResponse(BaseModel):
    """Hava durumu response modeli"""
    city: str
    temperature: float
    humidity: float
    rain_probability: float
    description: str
    timestamp: str


def get_city_coordinates(city: str) -> tuple:
    """
    Şehir adından koordinatları bul (basit mapping)
    Open-Meteo için koordinat gerekiyor
    """
    city_coords = {
        # Büyükşehirler
        "Istanbul": (41.0082, 28.9784),
        "Ankara": (39.9334, 32.8597),
        "Izmir": (38.4237, 27.1428),
        "Bursa": (40.1826, 29.0665),
        "Antalya": (36.8969, 30.7133),
        "Adana": (36.9914, 35.3308),
        "Konya": (37.8746, 32.4932),
        "Gaziantep": (37.0662, 37.3833),
        "Mersin": (36.8000, 34.6333),
        "Diyarbakir": (37.9144, 40.2306),
        "Kayseri": (38.7312, 35.4787),
        "Eskisehir": (39.7767, 30.5206),
        "Urfa": (37.1674, 38.7955),  # Şanlıurfa
        "Samsun": (41.2867, 36.3300),
        "Malatya": (38.3552, 38.3095),
        "Kahramanmaras": (37.5858, 36.9371),
        "Erzurum": (39.9043, 41.2679),
        "Van": (38.4891, 43.4089),
        "Batman": (37.8812, 41.1351),
        "Elazig": (38.6748, 39.2226),
        "Isparta": (37.7648, 30.5566),
        "Denizli": (37.7765, 29.0864),
        "Trabzon": (41.0015, 39.7178),
        "Ordu": (40.9839, 37.8764),
        "Kocaeli": (40.8533, 29.8815),
        "Sakarya": (40.7569, 30.3781),
        "Tekirdag": (40.9833, 27.5167),
        "Balikesir": (39.6484, 27.8826),
        "Manisa": (38.6191, 27.4289),
        "Aydin": (37.8444, 27.8458),
        "Mugla": (37.2153, 28.3636),
        # Küçük harf alternatifleri
        "istanbul": (41.0082, 28.9784),
        "ankara": (39.9334, 32.8597),
        "izmir": (38.4237, 27.1428),
        "bursa": (40.1826, 29.0665),
        "antalya": (36.8969, 30.7133),
        "adana": (36.9914, 35.3308),
        "konya": (37.8746, 32.4932),
        "gaziantep": (37.0662, 37.3833),
        "mersin": (36.8000, 34.6333),
        "diyarbakir": (37.9144, 40.2306),
        "kayseri": (38.7312, 35.4787),
        "eskisehir": (39.7767, 30.5206),
        "urfa": (37.1674, 38.7955),
        "samsun": (41.2867, 36.3300),
        "malatya": (38.3552, 38.3095),
        "kahramanmaras": (37.5858, 36.9371),
        "erzurum": (39.9043, 41.2679),
        "van": (38.4891, 43.4089),
        "batman": (37.8812, 41.1351),
        "elazig": (38.6748, 39.2226),
        "isparta": (37.7648, 30.5566),
        "denizli": (37.7765, 29.0864),
        "trabzon": (41.0015, 39.7178),
        "ordu": (40.9839, 37.8764),
        "kocaeli": (40.8533, 29.8815),
        "sakarya": (40.7569, 30.3781),
        "tekirdag": (40.9833, 27.5167),
        "balikesir": (39.6484, 27.8826),
        "manisa": (37.8444, 27.8458),
        "aydin": (37.8444, 27.8458),
        "mugla": (37.2153, 28.3636),
        "Bandirma": (40.3522, 27.9767),
        "bandirma": (40.3522, 27.9767),
    }
    
    # Şehir adını normalize et
    city_normalized = city.strip()
    if city_normalized in city_coords:
        return city_coords[city_normalized]
    
    # Varsayılan olarak İstanbul koordinatları
    return (41.0082, 28.9784)


def get_weather_from_api(city: str) -> dict:
    """
    Open-Meteo API'den hava durumu verisi çek (ücretsiz, API anahtarı gerektirmiyor)
    """
    try:
        # Şehir koordinatlarını al
        latitude, longitude = get_city_coordinates(city)
        
        # Open-Meteo API parametreleri
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code",
            "timezone": "Europe/Istanbul",
            "forecast_days": 1
        }
        
        response = requests.get(WEATHER_API_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        current = data.get("current", {})
        
        # Sıcaklık
        temperature = float(current.get("temperature_2m", 20))
        
        # Nem
        humidity = float(current.get("relative_humidity_2m", 50))
        
        # Yağış (mm)
        precipitation = float(current.get("precipitation", 0))
        
        # Yağış ihtimali hesapla
        if precipitation > 0:
            rain_probability = min(precipitation * 30, 100)
        else:
            # Weather code'a göre yağış ihtimali
            weather_code = int(current.get("weather_code", 0))
            # WMO Weather Code: 0-3 açık, 45-48 sis, 51-67 yağmur, 71-77 kar, 80-99 fırtına
            if weather_code >= 51 and weather_code <= 67:
                rain_probability = 80.0
            elif weather_code >= 80 and weather_code <= 99:
                rain_probability = 90.0
            elif weather_code >= 45 and weather_code <= 48:
                rain_probability = 20.0
            else:
                rain_probability = 10.0
        
        # Açıklama
        weather_descriptions = {
            0: "Açık", 1: "Çoğunlukla açık", 2: "Kısmen bulutlu",
            3: "Bulutlu", 45: "Sisli", 48: "Donlu sis",
            51: "Hafif çisenti", 53: "Orta çisenti", 55: "Yoğun çisenti",
            56: "Hafif donlu çisenti", 57: "Yoğun donlu çisenti",
            61: "Hafif yağmur", 63: "Orta yağmur", 65: "Yoğun yağmur",
            66: "Hafif donlu yağmur", 67: "Yoğun donlu yağmur",
            71: "Hafif kar", 73: "Orta kar", 75: "Yoğun kar",
            77: "Kar taneleri", 80: "Hafif sağanak", 81: "Orta sağanak",
            82: "Yoğun sağanak", 85: "Hafif kar sağanağı", 86: "Yoğun kar sağanağı",
            95: "Fırtına", 96: "Dolu ile fırtına", 99: "Şiddetli dolu ile fırtına"
        }
        
        weather_code = int(current.get("weather_code", 0))
        description = weather_descriptions.get(weather_code, "Bilinmiyor")
        
        return {
            "city": city,
            "temperature": round(temperature, 1),
            "humidity": round(humidity, 1),
            "rain_probability": round(min(rain_probability, 100), 1),
            "description": description
        }
        
    except requests.exceptions.RequestException:
        # API hatası durumunda simüle edilmiş veri döndür
        import random
        return {
            "city": city,
            "temperature": round(random.uniform(15, 30), 1),
            "humidity": round(random.uniform(40, 80), 1),
            "rain_probability": round(random.uniform(0, 30), 1),
            "description": "Simüle edilmiş veri (API erişilemedi)"
        }
    except Exception as e:
        # Hata durumunda varsayılan değerler
        return {
            "city": city,
            "temperature": 20.0,
            "humidity": 50.0,
            "rain_probability": 0.0,
            "description": "Varsayılan veri"
        }


def get_cached_weather(db: Session, city: str) -> Optional[WeatherCache]:
    """Cache'den hava durumu verisi getir (5 dakikadan eski değilse)"""
    cache = db.query(WeatherCache).filter(WeatherCache.city == city).first()
    
    if cache:
        # 5 dakika içindeyse cache'i kullan
        if cache.timestamp and (datetime.utcnow() - cache.timestamp) < timedelta(minutes=5):
            return cache
    
    return None


def save_weather_cache(db: Session, weather_data: dict):
    """Hava durumu verisini cache'e kaydet"""
    cache = db.query(WeatherCache).filter(WeatherCache.city == weather_data["city"]).first()
    
    if cache:
        # Mevcut cache'i güncelle
        cache.temperature = weather_data["temperature"]
        cache.humidity = weather_data["humidity"]
        cache.rain_probability = weather_data["rain_probability"]
        cache.description = weather_data["description"]
        cache.timestamp = datetime.utcnow()
    else:
        # Yeni cache oluştur
        cache = WeatherCache(
            city=weather_data["city"],
            temperature=weather_data["temperature"],
            humidity=weather_data["humidity"],
            rain_probability=weather_data["rain_probability"],
            description=weather_data["description"],
            timestamp=datetime.utcnow()
        )
        db.add(cache)
    
    db.commit()
    db.refresh(cache)


@router.get("/{city}", response_model=WeatherResponse)
async def get_weather(city: str, db: Session = Depends(get_db)):
    """
    Şehir için hava durumu bilgisi getir
    """
    try:
        # Önce cache'i kontrol et
        cached = get_cached_weather(db, city)
        
        if cached:
            return WeatherResponse(
                city=cached.city,
                temperature=cached.temperature,
                humidity=cached.humidity,
                rain_probability=cached.rain_probability,
                description=cached.description,
                timestamp=cached.timestamp.isoformat() if cached.timestamp else datetime.utcnow().isoformat()
            )
        
        # Cache yoksa API'den çek
        weather_data = get_weather_from_api(city)
        
        # Cache'e kaydet
        save_weather_cache(db, weather_data)
        
        return WeatherResponse(
            city=weather_data["city"],
            temperature=weather_data["temperature"],
            humidity=weather_data["humidity"],
            rain_probability=weather_data["rain_probability"],
            description=weather_data["description"],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hava durumu alınamadı: {str(e)}")

