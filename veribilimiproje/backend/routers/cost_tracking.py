"""
Maliyet takibi API endpoint'leri
Günlük, aylık maliyet kartları ve karşılaştırma
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
import calendar

try:
    from ..models.database import get_db, Prediction
except ImportError:
    from models.database import get_db, Prediction

router = APIRouter(prefix="/api/cost", tags=["cost"])


class DailyCostResponse(BaseModel):
    """Günlük maliyet response"""
    date: str
    cost: float
    water_used: float
    irrigations: int


class MonthlyCostResponse(BaseModel):
    """Aylık maliyet response"""
    year: int
    month: int
    month_name: str
    cost: float
    water_used: float
    irrigations: int
    daily_avg_cost: float


class CostComparisonResponse(BaseModel):
    """Maliyet karşılaştırma response"""
    current_period: dict
    previous_period: dict
    change_percentage: float
    change_amount: float


def calculate_water_usage(irrigations: int, avg_volume: float = 1.0) -> float:
    """Sulama sayısından su kullanımını hesapla"""
    return irrigations * avg_volume


def calculate_cost(water_usage: float, unit_price: float = 8.0) -> float:
    """Su kullanımından maliyeti hesapla"""
    return water_usage * unit_price


@router.get("/daily", response_model=List[DailyCostResponse])
async def get_daily_costs(
    device_id: Optional[str] = None,
    days: int = Query(30, description="Son kaç gün"),
    db: Session = Depends(get_db)
):
    """
    Günlük maliyet kartları getir
    """
    try:
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days-1)
        
        results = []
        current_date = start_date
        
        while current_date <= end_date:
            start_datetime = datetime.combine(current_date, datetime.min.time())
            end_datetime = datetime.combine(current_date, datetime.max.time())
            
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
            
            irrigations = predictions.count()
            water_used = calculate_water_usage(irrigations, 1.0)
            cost = calculate_cost(water_used, 8.0)
            
            results.append(DailyCostResponse(
                date=current_date.isoformat(),
                cost=round(cost, 2),
                water_used=round(water_used, 2),
                irrigations=irrigations
            ))
            
            current_date += timedelta(days=1)
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Maliyet verisi alınamadı: {str(e)}")


@router.get("/monthly", response_model=List[MonthlyCostResponse])
async def get_monthly_costs(
    device_id: Optional[str] = None,
    months: int = Query(12, description="Son kaç ay"),
    db: Session = Depends(get_db)
):
    """
    Aylık maliyet kartları getir
    """
    try:
        now = datetime.now()
        results = []
        
        for i in range(months):
            month = now.month - i
            year = now.year
            
            while month <= 0:
                month += 12
                year -= 1
            
            start_date = datetime(year, month, 1).date()
            last_day = calendar.monthrange(year, month)[1]
            end_date = datetime(year, month, last_day).date()
            
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())
            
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
            
            irrigations = predictions.count()
            water_used = calculate_water_usage(irrigations, 1.0)
            cost = calculate_cost(water_used, 8.0)
            
            # Günlük ortalama
            days_in_month = (end_date - start_date).days + 1
            daily_avg_cost = cost / days_in_month if days_in_month > 0 else 0
            
            month_names = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
            
            results.append(MonthlyCostResponse(
                year=year,
                month=month,
                month_name=month_names[month - 1],
                cost=round(cost, 2),
                water_used=round(water_used, 2),
                irrigations=irrigations,
                daily_avg_cost=round(daily_avg_cost, 2)
            ))
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Maliyet verisi alınamadı: {str(e)}")


@router.get("/comparison", response_model=CostComparisonResponse)
async def get_cost_comparison(
    device_id: Optional[str] = None,
    period: str = Query("monthly", description="monthly veya weekly"),
    db: Session = Depends(get_db)
):
    """
    Maliyet karşılaştırması (bu ay vs geçen ay)
    """
    try:
        now = datetime.now()
        
        if period == "monthly":
            # Bu ay
            current_start = datetime(now.year, now.month, 1)
            current_end = datetime.now()
            
            # Geçen ay
            if now.month == 1:
                prev_year = now.year - 1
                prev_month = 12
            else:
                prev_year = now.year
                prev_month = now.month - 1
            
            prev_start = datetime(prev_year, prev_month, 1)
            prev_last_day = calendar.monthrange(prev_year, prev_month)[1]
            prev_end = datetime(prev_year, prev_month, prev_last_day)
            
        else:  # weekly
            # Bu hafta
            days_since_monday = now.weekday()
            current_start = datetime.combine((now.date() - timedelta(days=days_since_monday)), datetime.min.time())
            current_end = datetime.now()
            
            # Geçen hafta
            prev_start = current_start - timedelta(days=7)
            prev_end = current_start - timedelta(seconds=1)
        
        # Bu dönem
        current_preds = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= current_start,
                    Prediction.timestamp <= current_end,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            current_preds = current_preds.filter(Prediction.device_id == device_id)
        
        current_irrigations = current_preds.count()
        current_water = calculate_water_usage(current_irrigations, 1.0)
        current_cost = calculate_cost(current_water, 8.0)
        
        # Önceki dönem
        prev_preds = db.query(Prediction)\
            .filter(
                and_(
                    Prediction.timestamp >= prev_start,
                    Prediction.timestamp <= prev_end,
                    Prediction.prediction == True
                )
            )
        
        if device_id:
            prev_preds = prev_preds.filter(Prediction.device_id == device_id)
        
        prev_irrigations = prev_preds.count()
        prev_water = calculate_water_usage(prev_irrigations, 1.0)
        prev_cost = calculate_cost(prev_water, 8.0)
        
        # Değişim
        change_amount = current_cost - prev_cost
        change_percentage = (change_amount / prev_cost * 100) if prev_cost > 0 else 0
        
        return CostComparisonResponse(
            current_period={
                "cost": round(current_cost, 2),
                "water_used": round(current_water, 2),
                "irrigations": current_irrigations,
                "start_date": current_start.isoformat(),
                "end_date": current_end.isoformat()
            },
            previous_period={
                "cost": round(prev_cost, 2),
                "water_used": round(prev_water, 2),
                "irrigations": prev_irrigations,
                "start_date": prev_start.isoformat(),
                "end_date": prev_end.isoformat()
            },
            change_percentage=round(change_percentage, 1),
            change_amount=round(change_amount, 2)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Karşılaştırma yapılamadı: {str(e)}")




