"""
Sensör verisi işleme fonksiyonları
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from datetime import datetime, timedelta
from typing import List, Optional
from .database import SensorData, Prediction


def create_sensor_data(db: Session, device_id: str, moisture_percent: float, raw_value: int):
    """Yeni sensör verisi kaydet"""
    sensor_data = SensorData(
        device_id=device_id,
        moisture_percent=moisture_percent,
        raw_value=raw_value,
        timestamp=datetime.utcnow()
    )
    db.add(sensor_data)
    db.commit()
    db.refresh(sensor_data)
    return sensor_data


def get_latest_sensor_data(db: Session, device_id: Optional[str] = None, limit: int = 50):
    """Son sensör verilerini getir"""
    query = db.query(SensorData)
    
    if device_id:
        query = query.filter(SensorData.device_id == device_id)
    
    return query.order_by(desc(SensorData.timestamp)).limit(limit).all()


def get_average_moisture(db: Session, device_id: str, count: int = 10) -> float:
    """Son N ölçümün nem ortalamasını hesapla"""
    latest_data = db.query(SensorData.moisture_percent)\
        .filter(SensorData.device_id == device_id)\
        .order_by(desc(SensorData.timestamp))\
        .limit(count)\
        .all()
    
    if not latest_data:
        return 50.0  # Varsayılan değer
    
    values = [row[0] for row in latest_data]
    return sum(values) / len(values)


def get_recent_predictions(db: Session, device_id: str, count: int = 5) -> List[bool]:
    """Son N tahmin sonucunu getir"""
    predictions = db.query(Prediction.prediction)\
        .filter(Prediction.device_id == device_id)\
        .order_by(desc(Prediction.timestamp))\
        .limit(count)\
        .all()
    
    return [pred[0] for pred in predictions]




