"""
Backend başlatma scripti
Backend klasöründen çalıştırılır: python run.py
"""

import sys
import os

# Proje root'unu Python path'ine ekle
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

import uvicorn

if __name__ == "__main__":
    # Backend'i package olarak çalıştır
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[project_root]
    )

