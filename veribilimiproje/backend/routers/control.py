"""
Donanım kontrol API endpoint'leri
Donanım cihazları bu endpoint'i çağırarak sulama komutu alır
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime

try:
    from ..models.database import get_db, Prediction, SensorData
    from ..models.sensor import get_average_moisture, get_recent_predictions
    from ..ml.model import get_predictor
    from ..routers.weather import get_weather_from_api
except ImportError:
    from models.database import get_db, Prediction, SensorData
    from models.sensor import get_average_moisture, get_recent_predictions
    from ml.model import get_predictor
    from routers.weather import get_weather_from_api

router = APIRouter(prefix="/api/control", tags=["control"])


class ControlResponse(BaseModel):
    """Kontrol response modeli"""
    device_id: str
    should_irrigate: bool  # True = pompa açılmalı, False = kapatılmalı
    status: str  # "sufficient", "irrigate", "waiting"
    moisture_percent: float
    last_prediction: bool
    confidence: float
    message: str


@router.get("", response_model=ControlResponse)
async def get_control_command(
    device_id: str = Query(..., description="Cihaz kimliği"),
    city: str = Query("Istanbul", description="Şehir adı"),
    db: Session = Depends(get_db)
):
    """
    Donanım için sulama kontrol komutu döndür
    
    Donanım bu endpoint'i düzenli olarak çağırarak pompa durumunu öğrenir.
    """
    try:
        # Son sensör verisini kontrol et
        latest_sensor = db.query(SensorData)\
            .filter(SensorData.device_id == device_id)\
            .order_by(SensorData.timestamp.desc())\
            .first()
        
        if not latest_sensor:
            # Sensör verisi yoksa bekleme durumu
            return ControlResponse(
                device_id=device_id,
                should_irrigate=False,
                status="waiting",
                moisture_percent=0.0,
                last_prediction=False,
                confidence=0.0,
                message="Sensör verisi bulunamadı, bekleniyor..."
            )
        
        moisture_percent = latest_sensor.moisture_percent
        
        # Son tahmini kontrol et
        latest_prediction = db.query(Prediction)\
            .filter(Prediction.device_id == device_id)\
            .order_by(Prediction.timestamp.desc())\
            .first()
        
        # Eğer son tahmin 5 dakikadan eskiyse yeni tahmin yap
        should_make_new_prediction = True
        if latest_prediction:
            time_diff = datetime.utcnow() - latest_prediction.timestamp
            if time_diff.total_seconds() < 300:  # 5 dakika
                should_make_new_prediction = False
        
        if should_make_new_prediction:
            # Yeni tahmin yap
            try:
                # Hava durumu verisini al
                try:
                    weather_data = get_weather_from_api(city)
                    temperature = weather_data["temperature"]
                    humidity = weather_data["humidity"]
                    rain_probability = weather_data["rain_probability"]
                except Exception:
                    temperature = 20.0
                    humidity = 50.0
                    rain_probability = 0.0
                
                # Son 10 nem ortalaması
                avg_moisture_10 = get_average_moisture(db, device_id, 10)
                
                # Son 5 tahmin ortalaması
                recent_predictions = get_recent_predictions(db, device_id, 5)
                avg_prediction_5 = sum(recent_predictions) / len(recent_predictions) if recent_predictions else 0.0
                
                # ML modelinden tahmin al
                predictor = get_predictor()
                features = {
                    "moisture_percent": moisture_percent,
                    "temperature": temperature,
                    "humidity": humidity,
                    "rain_probability": rain_probability,
                    "avg_moisture_10": avg_moisture_10,
                    "avg_prediction_5": avg_prediction_5
                }
                last_prediction, confidence = predictor.predict(features)
                
                # Tahmini veritabanına kaydet
                prediction_record = Prediction(
                    device_id=device_id,
                    moisture_percent=moisture_percent,
                    temperature=temperature,
                    humidity=humidity,
                    rain_probability=rain_probability,
                    avg_moisture_10=avg_moisture_10,
                    prediction=last_prediction,
                    confidence=confidence,
                    timestamp=datetime.utcnow()
                )
                db.add(prediction_record)
                db.commit()
                
            except Exception as e:
                # Tahmin yapılamazsa son tahmini kullan
                print(f"Yeni tahmin yapılamadı: {e}")
                if latest_prediction:
                    last_prediction = latest_prediction.prediction
                    confidence = latest_prediction.confidence
                else:
                    # Hiç tahmin yoksa nem değerine göre karar ver
                    last_prediction = moisture_percent < 30
                    confidence = 0.5
        else:
            # Son tahmini kullan
            last_prediction = latest_prediction.prediction
            confidence = latest_prediction.confidence
        
        # Durum belirleme
        if moisture_percent > 60:
            status = "sufficient"
            should_irrigate = False
            message = "Nem seviyesi yeterli"
        elif last_prediction:
            status = "irrigate"
            should_irrigate = True
            message = f"Sulama gerekli (Güven: {confidence:.1%})"
        else:
            status = "sufficient"
            should_irrigate = False
            message = "Sulama gerekmiyor"
        
        return ControlResponse(
            device_id=device_id,
            should_irrigate=should_irrigate,
            status=status,
            moisture_percent=moisture_percent,
            last_prediction=last_prediction,
            confidence=confidence,
            message=message
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kontrol komutu alınamadı: {str(e)}")

