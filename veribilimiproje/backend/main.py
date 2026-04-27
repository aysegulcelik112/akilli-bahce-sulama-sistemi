"""
Akıllı Bahçe Sulama Sistemi - FastAPI Backend
Ana uygulama dosyası
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

try:
    # Package olarak çalıştırıldığında
    from .models.database import init_db
    from .routers import sensor, weather, predict, control, reports
except ImportError:
    # Doğrudan çalıştırıldığında
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from models.database import init_db
    from routers import sensor, weather, predict, control, reports

# FastAPI uygulaması oluştur
app = FastAPI(
    title="Akıllı Bahçe Sulama Sistemi API",
    description="Donanım, backend ve AI entegrasyonlu bahçe sulama sistemi",
    version="1.0.0"
)

# CORS ayarları (frontend'den erişim için)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production'da spesifik domain'ler belirtilmeli
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router'ları ekle
app.include_router(sensor.router)
app.include_router(weather.router)
app.include_router(predict.router)
app.include_router(control.router)
app.include_router(reports.router)


@app.on_event("startup")
async def startup_event():
    """Uygulama başlatıldığında çalışır"""
    print("Backend başlatılıyor...")
    init_db()
    print("Backend hazır!")


@app.get("/")
async def root():
    """Ana sayfa"""
    return {
        "message": "Akıllı Bahçe Sulama Sistemi API",
        "version": "1.0.0",
        "endpoints": {
            "sensor": "/api/sensor",
            "weather": "/api/weather/{city}",
            "predict": "/api/predict",
            "control": "/api/control?device_id={device_id}",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Sağlık kontrolü"""
    return {"status": "ok"}


# Frontend dosyalarını serve et (opsiyonel)
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")
    
    @app.get("/app")
    async def serve_frontend():
        """Frontend'i serve et"""
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"message": "Frontend bulunamadı"}

