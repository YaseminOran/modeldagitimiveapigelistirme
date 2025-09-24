#!/usr/bin/env python3
"""
Flask API - Titanic Hayatta Kalma Tahmini Servisi
Basit REST API ile model servis etme
"""

from flask import Flask, request, jsonify
import os
import sys
from datetime import datetime
import traceback

# Predictor sınıfını import et
from predict import TitanicPredictor, create_sample_data

app = Flask(__name__)

# Global predictor instance
predictor = None


def init_predictor():
    """Predictor'ı başlatır"""
    global predictor
    try:
        predictor = TitanicPredictor()
        print("✅ Predictor başarıyla yüklendi")
        return True
    except Exception as e:
        print(f"❌ Predictor yüklenirken hata: {e}")
        return False


@app.route('/', methods=['GET'])
def home():
    """Ana sayfa - API bilgileri"""
    return jsonify({
        'service': 'Titanic Survival Prediction API',
        'version': '1.0',
        'description': 'Titanic yolcularının hayatta kalma tahminini yapar',
        'endpoints': {
            'GET /': 'API bilgileri',
            'GET /health': 'Sistem durumu',
            'POST /predict': 'Hayatta kalma tahmini',
            'GET /sample': 'Örnek veri formatları',
            'GET /model-info': 'Model bilgileri'
        },
        'timestamp': datetime.now().isoformat()
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Sağlık kontrolü"""
    global predictor
    
    model_loaded = predictor is not None and predictor.model is not None
    
    status = {
        'status': 'healthy' if model_loaded else 'unhealthy',
        'model_loaded': model_loaded,
        'timestamp': datetime.now().isoformat()
    }
    
    if model_loaded:
        status['model_path'] = predictor.model_path
    
    return jsonify(status), 200 if model_loaded else 503


@app.route('/predict', methods=['POST'])
def predict():
    """Tahmin endpoint'i"""
    global predictor
    
    try:
        # Model yüklü mü kontrol et
        if predictor is None or predictor.model is None:
            return jsonify({
                'error': 'Model yüklenmemiş',
                'status': 'error'
            }), 503
        
        # Request verilerini al
        if not request.is_json:
            return jsonify({
                'error': 'Content-Type application/json olmalı',
                'status': 'error'
            }), 400
        
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'JSON verisi gerekli',
                'status': 'error'
            }), 400
        
        # Tahmin yap
        result = predictor.predict(data)
        
        # Başarılı response
        response = {
            'prediction': result['prediction'],
            'probability': result['probability'],
            'prediction_text': result['prediction_text'],
            'confidence': result['confidence'],
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except ValueError as e:
        return jsonify({
            'error': f'Veri doğrulama hatası: {str(e)}',
            'status': 'error'
        }), 400
        
    except Exception as e:
        print(f"❌ Tahmin hatası: {e}")
        print(traceback.format_exc())
        
        return jsonify({
            'error': 'İç server hatası',
            'status': 'error'
        }), 500


@app.route('/sample', methods=['GET'])
def get_sample_data():
    """Örnek veri formatları"""
    try:
        sample_data = create_sample_data()
        
        response = {
            'description': 'Örnek veri formatları ve test cases',
            'required_fields': {
                'pclass': 'Yolcu sınıfı (1, 2, 3)',
                'sex': 'Cinsiyet ("male", "female")',
                'age': 'Yaş (sayı)',
                'sibsp': 'Kardeş/eş sayısı (sayı)',
                'parch': 'Ebeveyn/çocuk sayısı (sayı)',
                'fare': 'Bilet ücreti (sayı)'
            },
            'examples': sample_data,
            'curl_example': {
                'survivor': 'curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d \'{"pclass": 1, "sex": "female", "age": 29, "sibsp": 0, "parch": 0, "fare": 211.3375}\'',
                'non_survivor': 'curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d \'{"pclass": 3, "sex": "male", "age": 22, "sibsp": 1, "parch": 0, "fare": 7.25}\''
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'error': f'Örnek veri hatası: {str(e)}',
            'status': 'error'
        }), 500


@app.route('/model-info', methods=['GET'])
def get_model_info():
    """Model bilgileri"""
    global predictor
    
    try:
        if predictor is None:
            return jsonify({
                'error': 'Model yüklenmemiş',
                'status': 'error'
            }), 503
        
        model_info = predictor.get_model_info()
        
        response = {
            'model_info': model_info,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'error': f'Model bilgisi hatası: {str(e)}',
            'status': 'error'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """404 hata işleyicisi"""
    return jsonify({
        'error': 'Endpoint bulunamadı',
        'status': 'error',
        'available_endpoints': ['/', '/health', '/predict', '/sample', '/model-info']
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """405 hata işleyicisi"""
    return jsonify({
        'error': 'HTTP metodu desteklenmiyor',
        'status': 'error'
    }), 405


@app.errorhandler(500)
def internal_error(error):
    """500 hata işleyicisi"""
    return jsonify({
        'error': 'İç server hatası',
        'status': 'error'
    }), 500


def main():
    """Ana fonksiyon"""
    print("🚀 Titanic API Başlatılıyor...")
    print("=" * 50)
    
    # Model dizinini kontrol et
    if not os.path.exists('models'):
        print("❌ 'models' dizini bulunamadı!")
        print("💡 Önce 'python src/model.py' komutunu çalıştırın.")
        return False
    
    if not os.path.exists('models/titanic_model.pkl'):
        print("❌ Model dosyası bulunamadı!")
        print("💡 Önce 'python src/model.py' komutunu çalıştırın.")
        return False
    
    # Predictor'ı başlat
    if not init_predictor():
        print("❌ Predictor başlatılamadı!")
        return False
    
    print("✅ Model başarıyla yüklendi")
    print("🌐 API Endpoints:")
    print("  GET  / : API bilgileri")
    print("  GET  /health : Sistem durumu")
    print("  POST /predict : Tahmin yap")
    print("  GET  /sample : Örnek veriler")
    print("  GET  /model-info : Model bilgileri")
    print("=" * 50)
    print("🚀 API başlatılıyor: http://localhost:5000")
    print("💡 Çıkış için Ctrl+C basın")
    
    try:
        # Flask uygulamasını başlat
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,  # Production'da False olmalı
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n👋 API kapatılıyor...")
        return True
    
    except Exception as e:
        print(f"❌ API başlatılırken hata: {e}")
        return False


if __name__ == "__main__":
    main()