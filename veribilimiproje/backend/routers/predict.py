"""
AI Tahmin API endpoint'leri
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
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

router = APIRouter(prefix="/api/predict", tags=["predict"])


class PredictRequest(BaseModel):
    """Tahmin request modeli"""
    device_id: str
    city: Optional[str] = "Istanbul"  # Varsayılan şehir


class PredictResponse(BaseModel):
    """Tahmin response modeli"""
    device_id: str
    prediction: bool  # True = sulama gerekli, False = gerekmez
    confidence: float
    moisture_percent: float
    temperature: float
    humidity: float
    rain_probability: float
    avg_moisture_10: float
    timestamp: str


@router.post("", response_model=PredictResponse)
async def make_prediction(
    request: PredictRequest,
    db: Session = Depends(get_db)
):
    """
    Yapay zekâ ile sulama tahmini yap
    """
    try:
        # Son nem değerini al
        latest_sensor_data = db.query(SensorData)\
            .filter(SensorData.device_id == request.device_id)\
            .order_by(SensorData.timestamp.desc())\
            .first()
        
        if not latest_sensor_data:
            raise HTTPException(
                status_code=404,
                detail="Cihaz için sensör verisi bulunamadı"
            )
        
        moisture_percent = latest_sensor_data.moisture_percent
        
        # Hava durumu verisini al
        try:
            weather_data = get_weather_from_api(request.city)
            temperature = weather_data["temperature"]
            humidity = weather_data["humidity"]
            rain_probability = weather_data["rain_probability"]
        except Exception as e:
            # Hava durumu alınamazsa varsayılan değerler kullan
            print(f"Hava durumu alınamadı, varsayılan değerler kullanılıyor: {e}")
            temperature = 20.0
            humidity = 50.0
            rain_probability = 0.0
        
        # Son 10 nem ortalaması
        avg_moisture_10 = get_average_moisture(db, request.device_id, 10)
        
        # Son 5 tahmin ortalaması
        recent_predictions = get_recent_predictions(db, request.device_id, 5)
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
        
        prediction, confidence = predictor.predict(features)
        
        # Tahmini veritabanına kaydet
        prediction_record = Prediction(
            device_id=request.device_id,
            moisture_percent=moisture_percent,
            temperature=temperature,
            humidity=humidity,
            rain_probability=rain_probability,
            avg_moisture_10=avg_moisture_10,
            prediction=prediction,
            confidence=confidence,
            timestamp=datetime.utcnow()
        )
        db.add(prediction_record)
        db.commit()
        db.refresh(prediction_record)
        
        return PredictResponse(
            device_id=request.device_id,
            prediction=prediction,
            confidence=confidence,
            moisture_percent=moisture_percent,
            temperature=temperature,
            humidity=humidity,
            rain_probability=rain_probability,
            avg_moisture_10=avg_moisture_10,
            timestamp=prediction_record.timestamp.isoformat() if prediction_record.timestamp else datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin yapılamadı: {str(e)}")


@router.get("/history", response_model=List[PredictResponse])
async def get_prediction_history(
    device_id: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Tahmin geçmişini getir
    """
    try:
        query = db.query(Prediction)
        
        if device_id:
            query = query.filter(Prediction.device_id == device_id)
        
        predictions = query.order_by(Prediction.timestamp.desc()).limit(limit).all()
        
        return [
            PredictResponse(
                device_id=pred.device_id,
                prediction=pred.prediction,
                confidence=pred.confidence,
                moisture_percent=pred.moisture_percent,
                temperature=pred.temperature,
                humidity=pred.humidity,
                rain_probability=pred.rain_probability,
                avg_moisture_10=pred.avg_moisture_10,
                timestamp=pred.timestamp.isoformat() if pred.timestamp else ""
            )
            for pred in predictions
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin geçmişi getirilemedi: {str(e)}")

