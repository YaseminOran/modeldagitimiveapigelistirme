#!/usr/bin/env python3
"""
Tahmin fonksiyonları
Model yüklemesi ve tahmin işlemleri için yardımcı fonksiyonlar
"""

import joblib
import numpy as np
import json
import os


class TitanicPredictor:
    """Titanic hayatta kalma tahmini sınıfı"""
    
    def __init__(self, model_path='models/titanic_model.pkl'):
        """Predictor'ı başlatır"""
        self.model = None
        self.model_info = None
        self.model_path = model_path
        self.load_model()
    
    def load_model(self):
        """Modeli yükler"""
        try:
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model dosyası bulunamadı: {self.model_path}")
            
            self.model = joblib.load(self.model_path)
            
            # Model bilgilerini yükle
            info_path = 'models/model_info.json'
            if os.path.exists(info_path):
                with open(info_path, 'r', encoding='utf-8') as f:
                    self.model_info = json.load(f)
            
            print(f"✅ Model yüklendi: {self.model_path}")
            
        except Exception as e:
            print(f"❌ Model yüklenirken hata: {e}")
            raise e
    
    def validate_input(self, data):
        """Girdi verilerini doğrular"""
        required_fields = ['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare']
        
        # Gerekli alanları kontrol et
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Gerekli alan eksik: {field}")
        
        # Veri tiplerini kontrol et
        try:
            pclass = int(data['pclass'])
            if pclass not in [1, 2, 3]:
                raise ValueError("pclass 1, 2 veya 3 olmalı")
            
            sex = data['sex'].lower()
            if sex not in ['male', 'female']:
                raise ValueError("sex 'male' veya 'female' olmalı")
            
            age = float(data['age'])
            if age < 0 or age > 150:
                raise ValueError("age 0-150 arasında olmalı")
            
            sibsp = int(data['sibsp'])
            if sibsp < 0:
                raise ValueError("sibsp negatif olamaz")
            
            parch = int(data['parch'])
            if parch < 0:
                raise ValueError("parch negatif olamaz")
            
            fare = float(data['fare'])
            if fare < 0:
                raise ValueError("fare negatif olamaz")
                
        except (ValueError, TypeError) as e:
            raise ValueError(f"Veri tipi hatası: {e}")
        
        return True
    
    def preprocess_input(self, data):
        """Girdi verilerini model için hazırlar"""
        # Cinsiyet kodlaması
        sex_encoded = 0 if data['sex'].lower() == 'male' else 1
        
        # Feature array oluştur
        features = [
            int(data['pclass']),
            sex_encoded,
            float(data['age']),
            int(data['sibsp']),
            int(data['parch']),
            float(data['fare'])
        ]
        
        return np.array([features])
    
    def predict(self, data):
        """Tahmin yapar"""
        if self.model is None:
            raise RuntimeError("Model yüklenmemiş")
        
        # Girdiyi doğrula
        self.validate_input(data)
        
        # Girdiyi hazırla
        features = self.preprocess_input(data)
        
        # Tahmin yap
        prediction = self.model.predict(features)[0]
        probability = self.model.predict_proba(features)[0]
        
        # Sonucu formatla
        result = {
            'prediction': int(prediction),
            'probability': float(probability[1]),  # Hayatta kalma olasılığı
            'prediction_text': 'Hayatta kalır' if prediction == 1 else 'Hayatta kalmaz',
            'confidence': float(max(probability))
        }
        
        return result
    
    def get_model_info(self):
        """Model bilgilerini döndürür"""
        if self.model_info:
            return self.model_info
        
        return {
            'model_type': 'RandomForestClassifier',
            'features': ['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare'],
            'status': 'Model bilgileri bulunamadı'
        }


def create_sample_data():
    """Örnek test verileri oluşturur"""
    sample_data = {
        "survivor_examples": [
            {
                "name": "Zengin kadın yolcu",
                "data": {
                    "pclass": 1,
                    "sex": "female",
                    "age": 29,
                    "sibsp": 0,
                    "parch": 0,
                    "fare": 211.3375
                }
            },
            {
                "name": "Çocuklu anne",
                "data": {
                    "pclass": 2,
                    "sex": "female",
                    "age": 30,
                    "sibsp": 0,
                    "parch": 2,
                    "fare": 23.0
                }
            }
        ],
        "non_survivor_examples": [
            {
                "name": "Fakir erkek yolcu",
                "data": {
                    "pclass": 3,
                    "sex": "male",
                    "age": 22,
                    "sibsp": 1,
                    "parch": 0,
                    "fare": 7.25
                }
            },
            {
                "name": "Yaşlı erkek yolcu",
                "data": {
                    "pclass": 3,
                    "sex": "male",
                    "age": 65,
                    "sibsp": 0,
                    "parch": 0,
                    "fare": 7.75
                }
            }
        ]
    }
    
    return sample_data


def test_predictor():
    """Predictor'ı test eder"""
    print("🧪 Predictor test ediliyor...")
    
    try:
        # Predictor oluştur
        predictor = TitanicPredictor()
        
        # Örnek verileri al
        sample_data = create_sample_data()
        
        print("📊 Test Sonuçları:")
        
        # Hayatta kalanları test et
        print("\n✅ Hayatta kalması beklenenler:")
        for example in sample_data["survivor_examples"]:
            result = predictor.predict(example["data"])
            print(f"  {example['name']}: {result['prediction_text']} "
                  f"(olasılık: {result['probability']:.3f})")
        
        # Hayatta kalmayanları test et
        print("\n❌ Hayatta kalmaması beklenenler:")
        for example in sample_data["non_survivor_examples"]:
            result = predictor.predict(example["data"])
            print(f"  {example['name']}: {result['prediction_text']} "
                  f"(olasılık: {result['probability']:.3f})")
        
        print("\n✅ Predictor testi başarılı!")
        
    except Exception as e:
        print(f"❌ Test hatası: {e}")


if __name__ == "__main__":
    test_predictor()