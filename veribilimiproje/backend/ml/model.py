"""
Makine Öğrenmesi Tahmin Modülü
RandomForestClassifier kullanarak sulama ihtiyacını tahmin eder
"""

try:
    import numpy as np  # type: ignore
    from sklearn.ensemble import RandomForestClassifier  # type: ignore
    from sklearn.model_selection import train_test_split  # type: ignore
except ImportError as e:
    raise ImportError(
        "ML kütüphaneleri yüklü değil. Lütfen şu komutu çalıştırın: "
        "pip install numpy scikit-learn"
    ) from e

import pickle
import os
from typing import Dict, Tuple, Any

# Model dosyası yolu
MODEL_FILE = "ml_model.pkl"


class IrrigationPredictor:
    """Sulama tahmin modeli"""
    
    def __init__(self):
        self.model = None
        self.model_trained = False
        
    def generate_synthetic_data(self, n_samples: int = 1000) -> Tuple[Any, Any]:
        """
        Eğitim için sentetik veri üretir
        Gerçek projede bu veriler gerçek sensör verilerinden gelecek
        """
        np.random.seed(42)
        
        # Özellikler: [nem_yüzdesi, sıcaklık, hava_nemi, yağış_ihtimali, son_10_nem_ort, son_5_tahmin_ort]
        X = np.zeros((n_samples, 6))
        y = np.zeros(n_samples)
        
        for i in range(n_samples):
            # Nem yüzdesi (0-100)
            moisture = np.random.uniform(0, 100)
            
            # Sıcaklık (5-40 derece)
            temperature = np.random.uniform(5, 40)
            
            # Hava nemi (20-100%)
            humidity = np.random.uniform(20, 100)
            
            # Yağış ihtimali (0-100%)
            rain_prob = np.random.uniform(0, 100)
            
            # Son 10 nem ortalaması
            avg_moisture_10 = moisture + np.random.uniform(-10, 10)
            avg_moisture_10 = np.clip(avg_moisture_10, 0, 100)
            
            # Son 5 tahmin ortalaması (0-1)
            avg_prediction_5 = np.random.uniform(0, 1)
            
            X[i] = [moisture, temperature, humidity, rain_prob, avg_moisture_10, avg_prediction_5]
            
            # Sulama ihtiyacı kuralları (basit mantık)
            # Düşük nem + yüksek sıcaklık + düşük yağış ihtimali = sulama gerekli
            if moisture < 30 and temperature > 25 and rain_prob < 30:
                y[i] = 1  # Sulama gerekli
            elif moisture < 20:
                y[i] = 1  # Çok düşük nem
            elif moisture > 60 and rain_prob > 50:
                y[i] = 0  # Yeterli nem ve yağmur bekleniyor
            else:
                y[i] = 0  # Sulama gerekmez
        
        return X, y
    
    def train(self):
        """Modeli eğit"""
        print("Model eğitiliyor...")
        
        # Sentetik veri üret
        X, y = self.generate_synthetic_data(n_samples=2000)
        
        # Veriyi böl
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # RandomForest modeli oluştur ve eğit
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train, y_train)
        
        # Test doğruluğu
        accuracy = self.model.score(X_test, y_test)
        print(f"Model eğitildi. Test Doğruluğu: {accuracy:.2%}")
        
        self.model_trained = True
        
        # Modeli kaydet
        self.save_model()
    
    def predict(self, features: Dict) -> Tuple[bool, float]:
        """
        Tahmin yap
        
        Args:
            features: {
                'moisture_percent': float,
                'temperature': float,
                'humidity': float,
                'rain_probability': float,
                'avg_moisture_10': float,
                'avg_prediction_5': float
            }
        
        Returns:
            (prediction, confidence): (bool, float)
            prediction: True = sulama gerekli, False = gerekmez
            confidence: Tahmin güvenilirliği (0-1)
        """
        if not self.model_trained:
            self.load_or_train()
        
        # Özellikleri diziye çevir
        X: Any = np.array([[
            features['moisture_percent'],
            features['temperature'],
            features['humidity'],
            features['rain_probability'],
            features['avg_moisture_10'],
            features['avg_prediction_5']
        ]])
        
        # Tahmin yap
        prediction: Any = self.model.predict(X)[0]
        
        # Güvenilirlik skoru (olasılık)
        probabilities: Any = self.model.predict_proba(X)[0]
        confidence = max(probabilities)
        
        return bool(prediction), float(confidence)
    
    def save_model(self, filepath: str = MODEL_FILE):
        """Modeli dosyaya kaydet"""
        if self.model is not None:
            with open(filepath, 'wb') as f:
                pickle.dump(self.model, f)
            print(f"Model kaydedildi: {filepath}")
    
    def load_model(self, filepath: str = MODEL_FILE) -> bool:
        """Modeli dosyadan yükle"""
        if os.path.exists(filepath):
            try:
                with open(filepath, 'rb') as f:
                    self.model = pickle.load(f)
                self.model_trained = True
                print(f"Model yüklendi: {filepath}")
                return True
            except Exception as e:
                print(f"Model yüklenirken hata: {e}")
                return False
        return False
    
    def load_or_train(self):
        """Modeli yükle, yoksa eğit"""
        if not self.load_model():
            self.train()


# Global model instance
_predictor = None


def get_predictor() -> IrrigationPredictor:
    """Model instance'ını döndür (singleton pattern)"""
    global _predictor
    if _predictor is None:
        _predictor = IrrigationPredictor()
        _predictor.load_or_train()
    return _predictor


