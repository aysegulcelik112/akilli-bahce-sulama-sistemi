"""
Veritabanı bağlantı ve model tanımlamaları
SQLite kullanılıyor, PostgreSQL'e geçiş için kolayca değiştirilebilir
"""

from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Veritabanı dosyası yolu
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_garden.db")

# SQLite için özel ayar
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL, 
        connect_args={"check_same_thread": False}  # SQLite için gerekli
    )
else:
    # PostgreSQL için
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class SensorData(Base):
    """Sensör verileri tablosu"""
    __tablename__ = "sensor_data"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, index=True)
    moisture_percent = Column(Float)
    raw_value = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "moisture_percent": self.moisture_percent,
            "raw_value": self.raw_value,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class Prediction(Base):
    """AI tahmin sonuçları tablosu"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, index=True)
    moisture_percent = Column(Float)
    temperature = Column(Float)
    humidity = Column(Float)
    rain_probability = Column(Float)
    avg_moisture_10 = Column(Float)
    prediction = Column(Boolean)  # True = sulama gerekli, False = gerekmez
    confidence = Column(Float)  # Tahmin güvenilirliği (0-1)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "id": self.id,
            "device_id": self.device_id,
            "moisture_percent": self.moisture_percent,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "rain_probability": self.rain_probability,
            "avg_moisture_10": self.avg_moisture_10,
            "prediction": self.prediction,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


class WeatherCache(Base):
    """Hava durumu cache tablosu (API çağrılarını azaltmak için)"""
    __tablename__ = "weather_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, unique=True, index=True)
    temperature = Column(Float)
    humidity = Column(Float)
    rain_probability = Column(Float)
    description = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            "city": self.city,
            "temperature": self.temperature,
            "humidity": self.humidity,
            "rain_probability": self.rain_probability,
            "description": self.description,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }


def init_db():
    """Veritabanı tablolarını oluştur"""
    Base.metadata.create_all(bind=engine)
    print("Veritabanı tabloları oluşturuldu")


def get_db():
    """Veritabanı session'ı döndür"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




