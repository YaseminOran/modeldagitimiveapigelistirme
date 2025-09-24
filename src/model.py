#!/usr/bin/env python3
"""
Basit Titanic Hayatta Kalma Tahmini Modeli
Bu script basit bir Random Forest modeli eğitir ve kaydeder.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
import seaborn as sns


def load_and_prepare_data():
    """Titanic veri setini yükler ve hazırlar"""
    print("📊 Titanic veri seti yükleniyor...")
    
    # Seaborn'dan Titanic veri setini yükle
    df = sns.load_dataset('titanic')
    
    print(f"✅ Veri yüklendi. Boyut: {df.shape}")
    print(f"📈 Sütunlar: {list(df.columns)}")
    
    return df


def clean_data(df):
    """Veriyi temizler ve hazırlar"""
    print("🧹 Veri temizleniyor...")
    
    # Gerekli sütunları seç
    features = ['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare']
    target = 'survived'
    
    # Veriyi kopyala
    clean_df = df[features + [target]].copy()
    
    # Eksik değerleri doldur
    clean_df['age'] = clean_df['age'].fillna(clean_df['age'].median())
    clean_df['fare'] = clean_df['fare'].fillna(clean_df['fare'].median())
    
    # Cinsiyet sütununu sayısal yap
    clean_df['sex'] = clean_df['sex'].map({'male': 0, 'female': 1})
    
    # Eksik değeri olan satırları kaldır
    clean_df = clean_df.dropna()
    
    print(f"✅ Temizleme tamamlandı. Final boyut: {clean_df.shape}")
    print(f"📊 Eksik değer sayısı: {clean_df.isnull().sum().sum()}")
    
    return clean_df


def train_model(df):
    """Modeli eğitir"""
    print("🤖 Model eğitiliyor...")
    
    # Özellikler ve hedef değişkeni ayır
    X = df[['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare']]
    y = df['survived']
    
    # Eğitim ve test verilerini ayır
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Random Forest modeli oluştur
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=10
    )
    
    # Modeli eğit
    model.fit(X_train, y_train)
    
    # Tahmin yap
    y_pred = model.predict(X_test)
    
    # Performansı değerlendir
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"✅ Model eğitimi tamamlandı!")
    print(f"📊 Test Accuracy: {accuracy:.4f}")
    print(f"🎯 Eğitim verisi boyutu: {X_train.shape}")
    print(f"🎯 Test verisi boyutu: {X_test.shape}")
    
    # Detaylı rapor
    print("\n📋 Detaylı Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Feature importance
    feature_names = ['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare']
    importance = model.feature_importances_
    
    print("\n🔍 Özellik Önem Sıralaması:")
    for name, imp in zip(feature_names, importance):
        print(f"  {name}: {imp:.4f}")
    
    return model, accuracy


def save_model(model, accuracy):
    """Modeli kaydeder"""
    print("💾 Model kaydediliyor...")
    
    # Models klasörünü oluştur
    os.makedirs('models', exist_ok=True)
    
    # Modeli kaydet
    model_path = 'models/titanic_model.pkl'
    joblib.dump(model, model_path)
    
    # Model bilgilerini kaydet
    model_info = {
        'model_type': 'RandomForestClassifier',
        'accuracy': accuracy,
        'features': ['pclass', 'sex', 'age', 'sibsp', 'parch', 'fare'],
        'feature_descriptions': {
            'pclass': 'Yolcu sınıfı (1, 2, 3)',
            'sex': 'Cinsiyet (0=male, 1=female)',
            'age': 'Yaş',
            'sibsp': 'Kardeş/eş sayısı',
            'parch': 'Ebeveyn/çocuk sayısı',
            'fare': 'Bilet ücreti'
        }
    }
    
    import json
    with open('models/model_info.json', 'w', encoding='utf-8') as f:
        json.dump(model_info, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Model kaydedildi: {model_path}")
    print(f"📄 Model bilgileri: models/model_info.json")


def test_model():
    """Kaydedilen modeli test eder"""
    print("🧪 Model test ediliyor...")
    
    # Modeli yükle
    model = joblib.load('models/titanic_model.pkl')
    
    # Test verileri (gerçek Titanic yolcuları)
    test_cases = [
        {
            'name': 'Zengin kadın yolcu',
            'data': [1, 1, 29, 0, 0, 211.3375],  # 1st class, female, 29 yaş
            'expected': 'Hayatta kalır'
        },
        {
            'name': 'Fakir erkek yolcu',
            'data': [3, 0, 22, 1, 0, 7.25],      # 3rd class, male, 22 yaş
            'expected': 'Hayatta kalmaz'
        },
        {
            'name': 'Çocuklu anne',
            'data': [2, 1, 30, 0, 2, 23.0],      # 2nd class, female, çocuklu
            'expected': 'Hayatta kalır'
        }
    ]
    
    print("📊 Test Sonuçları:")
    for case in test_cases:
        prediction = model.predict([case['data']])[0]
        probability = model.predict_proba([case['data']])[0][1]
        
        result = "Hayatta kalır" if prediction == 1 else "Hayatta kalmaz"
        
        print(f"  {case['name']}:")
        print(f"    Tahmin: {result} (olasılık: {probability:.3f})")
        print(f"    Beklenen: {case['expected']}")
        print()


def main():
    """Ana fonksiyon"""
    print("🚢 Titanic Model Eğitimi Başlıyor...")
    print("=" * 50)
    
    try:
        # Veriyi yükle ve hazırla
        df = load_and_prepare_data()
        clean_df = clean_data(df)
        
        # Modeli eğit
        model, accuracy = train_model(clean_df)
        
        # Modeli kaydet
        save_model(model, accuracy)
        
        # Modeli test et
        test_model()
        
        print("=" * 50)
        print("🎉 Model eğitimi başarıyla tamamlandı!")
        print("💡 Şimdi 'python src/api.py' ile API'yi başlatabilirsiniz.")
        
    except Exception as e:
        print(f"❌ Hata oluştu: {e}")
        return False
    
    return True


if __name__ == "__main__":
    main()