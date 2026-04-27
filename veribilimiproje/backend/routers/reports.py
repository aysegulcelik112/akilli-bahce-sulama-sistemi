"""
Raporlama API endpoint'leri
Günlük, haftalık, aylık raporlar ve PDF export
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
import calendar

try:
    from ..models.database import get_db, SensorData, Prediction
except ImportError:
    from models.database import get_db, SensorData, Prediction

router = APIRouter(prefix="/api/reports", tags=["reports"])


class ReportResponse(BaseModel):
    """Rapor response modeli"""
    period: str  # "daily", "weekly", "monthly"
    start_date: str
    end_date: str
    total_irrigations: int
    total_water_used: float  # m³
    total_cost: float  # TL
    avg_moisture: float
    avg_temperature: float
    savings: float  # TL (AI ile tasarruf edilen)
    savings_percentage: float


class SavingsAnalysis(BaseModel):
    """Tasarruf analizi modeli"""
    period: str
    total_irrigations: int
    water_used: float
    cost: float
    estimated_without_ai: float  # AI olmadan tahmini maliyet
    savings: float
    savings_percentage: float


def calculate_water_usage(irrigations: int, avg_volume: float = 1.0) -> float:
    """Sulama sayısından su kullanımını hesapla"""
    return irrigations * avg_volume


def calculate_cost(water_usage: float, unit_price: float = 8.0) -> float:
    """Su kullanımından maliyeti hesapla"""
    return water_usage * unit_price


@router.get("/daily", response_model=ReportResponse)
async def get_daily_report(
    device_id: Optional[str] = None,
    date: Optional[str] = Query(None, description="YYYY-MM-DD formatında tarih"),
    db: Session = Depends(get_db)
):
    """
    Günlük rapor getir
    """
    try:
        if date:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
        else:
            target_date = datetime.now().date()
        
        start_datetime = datetime.combine(target_date, datetime.min.time())
        end_datetime = datetime.combine(target_date, datetime.max.time())
        
        # Tahminleri say (sulama yapılanlar)
        predictions = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            predictions = predictions.filter(Prediction.device_id == device_id)
        
        total_irrigations = predictions.count()
        
        # Ortalama nem
        sensor_data = db.query(func.avg(SensorData.moisture_percent))\
            .filter(
                and_(
                    SensorData.timestamp >= start_datetime,
                    SensorData.timestamp <= end_datetime
                )
            )
        
        if device_id:
            sensor_data = sensor_data.filter(SensorData.device_id == device_id)
        
        avg_moisture = sensor_data.scalar() or 0.0
        
        # Ortalama sıcaklık
        avg_temp = db.query(func.avg(Prediction.temperature))\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime
                )
            )
        
        if device_id:
            avg_temp = avg_temp.filter(Prediction.device_id == device_id)
        
        avg_temperature = avg_temp.scalar() or 20.0
        
        # Su kullanımı ve maliyet (varsayılan: sulama başına 1 m³)
        total_water_used = calculate_water_usage(total_irrigations, 1.0)
        total_cost = calculate_cost(total_water_used, 8.0)
        
        # Tasarruf hesaplama (AI olmadan daha fazla sulama yapılacaktı)
        # Basit tahmin: AI olmadan %30 daha fazla sulama
        estimated_without_ai = total_irrigations * 1.3
        estimated_cost_without_ai = calculate_cost(calculate_water_usage(estimated_without_ai, 1.0), 8.0)
        savings = estimated_cost_without_ai - total_cost
        savings_percentage = (savings / estimated_cost_without_ai * 100) if estimated_cost_without_ai > 0 else 0
        
        return ReportResponse(
            period="daily",
            start_date=start_datetime.isoformat(),
            end_date=end_datetime.isoformat(),
            total_irrigations=total_irrigations,
            total_water_used=round(total_water_used, 2),
            total_cost=round(total_cost, 2),
            avg_moisture=round(avg_moisture, 1),
            avg_temperature=round(avg_temperature, 1),
            savings=round(savings, 2),
            savings_percentage=round(savings_percentage, 1)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rapor oluşturulamadı: {str(e)}")


@router.get("/weekly", response_model=ReportResponse)
async def get_weekly_report(
    device_id: Optional[str] = None,
    week_start: Optional[str] = Query(None, description="YYYY-MM-DD formatında hafta başlangıcı"),
    db: Session = Depends(get_db)
):
    """
    Haftalık rapor getir
    """
    try:
        if week_start:
            start_date = datetime.strptime(week_start, "%Y-%m-%d").date()
        else:
            # Bu haftanın başlangıcı (Pazartesi)
            today = datetime.now().date()
            days_since_monday = today.weekday()
            start_date = today - timedelta(days=days_since_monday)
        
        end_date = start_date + timedelta(days=6)
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())
        
        # Tahminleri say
        predictions = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            predictions = predictions.filter(Prediction.device_id == device_id)
        
        total_irrigations = predictions.count()
        
        # Ortalamalar
        avg_moisture = db.query(func.avg(SensorData.moisture_percent))\
            .filter(
                and_(
                    SensorData.timestamp >= start_datetime,
                    SensorData.timestamp <= end_datetime
                )
            )
        
        if device_id:
            avg_moisture = avg_moisture.filter(SensorData.device_id == device_id)
        
        avg_moisture_val = avg_moisture.scalar() or 0.0
        
        avg_temperature = db.query(func.avg(Prediction.temperature))\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime
                )
            )
        
        if device_id:
            avg_temperature = avg_temperature.filter(Prediction.device_id == device_id)
        
        avg_temp_val = avg_temperature.scalar() or 20.0
        
        # Hesaplamalar
        total_water_used = calculate_water_usage(total_irrigations, 1.0)
        total_cost = calculate_cost(total_water_used, 8.0)
        
        estimated_without_ai = total_irrigations * 1.3
        estimated_cost_without_ai = calculate_cost(calculate_water_usage(estimated_without_ai, 1.0), 8.0)
        savings = estimated_cost_without_ai - total_cost
        savings_percentage = (savings / estimated_cost_without_ai * 100) if estimated_cost_without_ai > 0 else 0
        
        return ReportResponse(
            period="weekly",
            start_date=start_datetime.isoformat(),
            end_date=end_datetime.isoformat(),
            total_irrigations=total_irrigations,
            total_water_used=round(total_water_used, 2),
            total_cost=round(total_cost, 2),
            avg_moisture=round(avg_moisture_val, 1),
            avg_temperature=round(avg_temp_val, 1),
            savings=round(savings, 2),
            savings_percentage=round(savings_percentage, 1)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rapor oluşturulamadı: {str(e)}")


@router.get("/monthly", response_model=ReportResponse)
async def get_monthly_report(
    device_id: Optional[str] = None,
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Aylık rapor getir
    """
    try:
        if year and month:
            start_date = datetime(year, month, 1).date()
            last_day = calendar.monthrange(year, month)[1]
            end_date = datetime(year, month, last_day).date()
        else:
            now = datetime.now()
            start_date = datetime(now.year, now.month, 1).date()
            last_day = calendar.monthrange(now.year, now.month)[1]
            end_date = datetime(now.year, now.month, last_day).date()
        
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time())
        
        # Tahminleri say
        predictions = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            predictions = predictions.filter(Prediction.device_id == device_id)
        
        total_irrigations = predictions.count()
        
        # Ortalamalar
        avg_moisture = db.query(func.avg(SensorData.moisture_percent))\
            .filter(
                and_(
                    SensorData.timestamp >= start_datetime,
                    SensorData.timestamp <= end_datetime
                )
            )
        
        if device_id:
            avg_moisture = avg_moisture.filter(SensorData.device_id == device_id)
        
        avg_moisture_val = avg_moisture.scalar() or 0.0
        
        avg_temperature = db.query(func.avg(Prediction.temperature))\
            .filter(
                and_(
                    Prediction.timestamp >= start_datetime,
                    Prediction.timestamp <= end_datetime
                )
            )
        
        if device_id:
            avg_temperature = avg_temperature.filter(Prediction.device_id == device_id)
        
        avg_temp_val = avg_temperature.scalar() or 20.0
        
        # Hesaplamalar
        total_water_used = calculate_water_usage(total_irrigations, 1.0)
        total_cost = calculate_cost(total_water_used, 8.0)
        
        estimated_without_ai = total_irrigations * 1.3
        estimated_cost_without_ai = calculate_cost(calculate_water_usage(estimated_without_ai, 1.0), 8.0)
        savings = estimated_cost_without_ai - total_cost
        savings_percentage = (savings / estimated_cost_without_ai * 100) if estimated_cost_without_ai > 0 else 0
        
        return ReportResponse(
            period="monthly",
            start_date=start_datetime.isoformat(),
            end_date=end_datetime.isoformat(),
            total_irrigations=total_irrigations,
            total_water_used=round(total_water_used, 2),
            total_cost=round(total_cost, 2),
            avg_moisture=round(avg_moisture_val, 1),
            avg_temperature=round(avg_temp_val, 1),
            savings=round(savings, 2),
            savings_percentage=round(savings_percentage, 1)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rapor oluşturulamadı: {str(e)}")


@router.get("/savings", response_model=SavingsAnalysis)
async def get_savings_analysis(
    device_id: Optional[str] = None,
    days: int = Query(30, description="Analiz edilecek gün sayısı"),
    db: Session = Depends(get_db)
):
    """
    Tasarruf analizi getir
    """
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # AI ile yapılan sulamalar
        predictions = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= start_date,
                    Prediction.timestamp <= end_date,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            predictions = predictions.filter(Prediction.device_id == device_id)
        
        total_irrigations = predictions.count()
        water_used = calculate_water_usage(total_irrigations, 1.0)
        cost = calculate_cost(water_used, 8.0)
        
        # AI olmadan tahmini
        estimated_without_ai = total_irrigations * 1.3
        estimated_water_without_ai = calculate_water_usage(estimated_without_ai, 1.0)
        estimated_cost_without_ai = calculate_cost(estimated_water_without_ai, 8.0)
        
        savings = estimated_cost_without_ai - cost
        savings_percentage = (savings / estimated_cost_without_ai * 100) if estimated_cost_without_ai > 0 else 0
        
        return SavingsAnalysis(
            period=f"{days} günlük",
            total_irrigations=total_irrigations,
            water_used=round(water_used, 2),
            cost=round(cost, 2),
            estimated_without_ai=round(estimated_cost_without_ai, 2),
            savings=round(savings, 2),
            savings_percentage=round(savings_percentage, 1)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tasarruf analizi oluşturulamadı: {str(e)}")




