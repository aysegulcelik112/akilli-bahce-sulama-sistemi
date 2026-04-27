"""
Sensör verisi API endpoint'leri
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

try:
    from ..models.database import get_db, SensorData
    from ..models.sensor import create_sensor_data, get_latest_sensor_data
except ImportError:
    from models.database import get_db, SensorData
    from models.sensor import create_sensor_data, get_latest_sensor_data

router = APIRouter(prefix="/api/sensor", tags=["sensor"])


class SensorDataRequest(BaseModel):
    """Sensör verisi request modeli"""
    device_id: str
    moisture_percent: float
    raw_value: int
    timestamp: Optional[int] = None


class SensorDataResponse(BaseModel):
    """Sensör verisi response modeli"""
    id: int
    device_id: str
    moisture_percent: float
    raw_value: int
    timestamp: str


@router.post("", response_model=SensorDataResponse)
async def receive_sensor_data(
    data: SensorDataRequest,
    db: Session = Depends(get_db)
):
    """
    Sensörden gelen veriyi kaydet
    USB donanımından gelen veriler için güvenli şekilde işlenir
    """
    try:
        # Veri validasyonu ve güvenlik kontrolleri
        # 1. Nem yüzdesi kontrolü (0-100 arası olmalı)
        moisture_percent = float(data.moisture_percent)
        if moisture_percent < 0:
            moisture_percent = 0.0
        elif moisture_percent > 100:
            moisture_percent = 100.0
        
        # 2. Raw value kontrolü (negatif olamaz)
        raw_value = int(data.raw_value)
        if raw_value < 0:
            raw_value = 0
        
        # 3. Device ID kontrolü (boş olamaz)
        device_id = str(data.device_id).strip()
        if not device_id:
            device_id = "UNKNOWN_DEVICE"
        
        # 4. Veriyi kaydet
        sensor_data = create_sensor_data(
            db=db,
            device_id=device_id,
            moisture_percent=moisture_percent,
            raw_value=raw_value
        )
        
        return SensorDataResponse(
            id=sensor_data.id,
            device_id=sensor_data.device_id,
            moisture_percent=sensor_data.moisture_percent,
            raw_value=sensor_data.raw_value,
            timestamp=sensor_data.timestamp.isoformat() if sensor_data.timestamp else datetime.utcnow().isoformat()
        )
    except ValueError as e:
        # Veri tipi hatası
        raise HTTPException(status_code=400, detail=f"Geçersiz veri formatı: {str(e)}")
    except Exception as e:
        # Genel hata
        raise HTTPException(status_code=500, detail=f"Veri kaydedilemedi: {str(e)}")


@router.get("/history", response_model=List[SensorDataResponse])
async def get_sensor_history(
    device_id: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Son sensör verilerini getir
    """
    try:
        sensor_data_list = get_latest_sensor_data(db=db, device_id=device_id, limit=limit)
        
        # Boş liste döndür (hata değil, sadece veri yok)
        if not sensor_data_list:
            return []
        
        result = []
        for item in sensor_data_list:
            try:
                result.append(SensorDataResponse(
                    id=item.id if item.id else 0,
                    device_id=item.device_id if item.device_id else "unknown",
                    moisture_percent=float(item.moisture_percent) if item.moisture_percent is not None else 0.0,
                    raw_value=int(item.raw_value) if item.raw_value is not None else 0,
                    timestamp=item.timestamp.isoformat() if item.timestamp else datetime.utcnow().isoformat()
                ))
            except Exception as item_error:
                # Hatalı kayıtları atla ve devam et
                print(f"Kayıt işlenirken hata: {item_error}")
                continue
        
        return result
    except Exception as e:
        print(f"Sensör geçmişi alınırken hata: {e}")
        # Hata durumunda boş liste döndür (frontend'e hata mesajı göndermek yerine)
        return []

