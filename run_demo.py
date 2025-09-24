#!/usr/bin/env python3
"""
Demo Script - Tüm işlemleri sırasıyla çalıştırır
Eğitim amaçlı, adım adım demo
"""

import subprocess
import time
import os
import sys
import threading
import requests
from pathlib import Path


class DemoRunner:
    """Demo çalıştırıcı sınıfı"""
    
    def __init__(self):
        self.api_process = None
        self.current_step = 0
        self.total_steps = 6
    
    def print_step(self, title, description=""):
        """Adım başlığını yazdırır"""
        self.current_step += 1
        print(f"\n{'='*60}")
        print(f"🚀 Adım {self.current_step}/{self.total_steps}: {title}")
        if description:
            print(f"📝 {description}")
        print(f"{'='*60}")
    
    def run_command(self, command, description="", check_output=True):
        """Komut çalıştırır"""
        print(f"💻 Çalıştırılıyor: {command}")
        
        try:
            if check_output:
                result = subprocess.run(
                    command, 
                    shell=True, 
                    capture_output=True, 
                    text=True, 
                    timeout=300
                )
                
                if result.returncode == 0:
                    print("✅ Başarılı!")
                    if result.stdout.strip():
                        print(f"📤 Çıktı:\n{result.stdout}")
                    return True
                else:
                    print("❌ Hata!")
                    if result.stderr.strip():
                        print(f"📤 Hata:\n{result.stderr}")
                    return False
            else:
                # Background process
                process = subprocess.Popen(command, shell=True)
                return process
                
        except subprocess.TimeoutExpired:
            print("⏰ Komut zaman aşımına uğradı!")
            return False
        except Exception as e:
            print(f"❌ Beklenmeyen hata: {e}")
            return False
    
    def wait_for_api(self, url="http://localhost:5000/health", timeout=30):
        """API'nin hazır olmasını bekler"""
        print(f"⏳ API'nin hazır olması bekleniyor... ({url})")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=2)
                if response.status_code == 200:
                    print("✅ API hazır!")
                    return True
            except:
                pass
            
            time.sleep(1)
            print(".", end="", flush=True)
        
        print("\n❌ API hazır olmadı!")
        return False
    
    def step_1_setup(self):
        """Adım 1: Kurulum ve hazırlık"""
        self.print_step(
            "Kurulum ve Hazırlık",
            "Gerekli dizinleri oluştur ve ortamı hazırla"
        )
        
        # Dizinleri oluştur
        os.makedirs("models", exist_ok=True)
        os.makedirs("results", exist_ok=True)
        
        print("✅ Dizinler oluşturuldu")
        
        # Python ortamını kontrol et
        print("🐍 Python ortamı kontrol ediliyor...")
        result = self.run_command("python --version")
        
        if not result:
            print("❌ Python bulunamadı!")
            return False
        
        # Gerekli kütüphaneleri kontrol et
        print("📦 Kütüphaneler kontrol ediliyor...")
        required_packages = ['flask', 'pandas', 'scikit-learn', 'seaborn', 'joblib']
        
        for package in required_packages:
            result = self.run_command(f"python -c 'import {package}'")
            if not result:
                print(f"❌ {package} kütüphanesi bulunamadı!")
                print("💡 Çözüm: pip install -r requirements.txt")
                return False
        
        print("✅ Tüm kütüphaneler mevcut!")
        return True
    
    def step_2_train_model(self):
        """Adım 2: Model eğitimi"""
        self.print_step(
            "Model Eğitimi",
            "Titanic veri seti ile Random Forest modeli eğit"
        )
        
        if not os.path.exists("src/model.py"):
            print("❌ src/model.py dosyası bulunamadı!")
            return False
        
        # Modeli eğit
        result = self.run_command("python src/model.py")
        
        if not result:
            print("❌ Model eğitimi başarısız!")
            return False
        
        # Model dosyasının oluştuğunu kontrol et
        if not os.path.exists("models/titanic_model.pkl"):
            print("❌ Model dosyası oluşmadı!")
            return False
        
        print("✅ Model başarıyla eğitildi ve kaydedildi!")
        
        # Model bilgilerini göster
        if os.path.exists("models/model_info.json"):
            print("📄 Model bilgileri:")
            with open("models/model_info.json", "r", encoding="utf-8") as f:
                import json
                info = json.load(f)
                print(f"   Model Tipi: {info.get('model_type')}")
                print(f"   Accuracy: {info.get('accuracy', 'N/A')}")
        
        return True
    
    def step_3_test_predictor(self):
        """Adım 3: Predictor test"""
        self.print_step(
            "Predictor Test",
            "Model tahmin fonksiyonlarını test et"
        )
        
        if not os.path.exists("src/predict.py"):
            print("❌ src/predict.py dosyası bulunamadı!")
            return False
        
        # Predictor'ı test et
        result = self.run_command("python src/predict.py")
        
        if not result:
            print("❌ Predictor testi başarısız!")
            return False
        
        print("✅ Predictor başarıyla test edildi!")
        return True
    
    def step_4_start_api(self):
        """Adım 4: API başlatma"""
        self.print_step(
            "API Başlatma",
            "Flask web servisini başlat"
        )
        
        if not os.path.exists("src/api.py"):
            print("❌ src/api.py dosyası bulunamadı!")
            return False
        
        # API'yi arka planda başlat
        print("🚀 API başlatılıyor...")
        self.api_process = self.run_command("python src/api.py", check_output=False)
        
        if not self.api_process:
            print("❌ API başlatılamadı!")
            return False
        
        # API'nin hazır olmasını bekle
        if not self.wait_for_api():
            return False
        
        print("✅ API başarıyla başlatıldı!")
        print("🌐 API Adresi: http://localhost:5000")
        return True
    
    def step_5_test_api(self):
        """Adım 5: API testleri"""
        self.print_step(
            "API Testleri",
            "Tüm endpoint'leri test et"
        )
        
        # Basit testler
        test_cases = [
            {
                "name": "Sağlık Kontrolü",
                "url": "http://localhost:5000/health",
                "method": "GET"
            },
            {
                "name": "Ana Sayfa",
                "url": "http://localhost:5000/",
                "method": "GET"
            },
            {
                "name": "Hayatta Kalan Tahmini",
                "url": "http://localhost:5000/predict",
                "method": "POST",
                "data": {
                    "pclass": 1,
                    "sex": "female",
                    "age": 29,
                    "sibsp": 0,
                    "parch": 0,
                    "fare": 211.3375
                }
            }
        ]
        
        for test in test_cases:
            print(f"\n🧪 Test: {test['name']}")
            
            try:
                if test['method'] == 'GET':
                    response = requests.get(test['url'], timeout=10)
                else:
                    response = requests.post(test['url'], json=test['data'], timeout=10)
                
                if response.status_code == 200:
                    print(f"✅ Başarılı! (Status: {response.status_code})")
                    
                    # Tahmin sonucunu göster
                    if 'predict' in test['url']:
                        data = response.json()
                        prediction = data.get('prediction_text', 'N/A')
                        probability = data.get('probability', 'N/A')
                        print(f"   📊 Tahmin: {prediction} (Olasılık: {probability})")
                else:
                    print(f"⚠️  Beklenmeyen status: {response.status_code}")
                    
            except Exception as e:
                print(f"❌ Test hatası: {e}")
                return False
        
        print("\n✅ API testleri başarılı!")
        return True
    
    def step_6_demo_scenarios(self):
        """Adım 6: Demo senaryoları"""
        self.print_step(
            "Demo Senaryoları",
            "Farklı yolcu profilleri ile tahmin örnekleri"
        )
        
        scenarios = [
            {
                "name": "💎 Zengin Kadın (1. Sınıf)",
                "data": {"pclass": 1, "sex": "female", "age": 29, "sibsp": 0, "parch": 0, "fare": 211.3375},
                "expected": "Hayatta kalır"
            },
            {
                "name": "👨‍🔧 Fakir Erkek (3. Sınıf)",
                "data": {"pclass": 3, "sex": "male", "age": 22, "sibsp": 1, "parch": 0, "fare": 7.25},
                "expected": "Hayatta kalmaz"
            },
            {
                "name": "👩‍👧‍👦 Çocuklu Anne (2. Sınıf)",
                "data": {"pclass": 2, "sex": "female", "age": 30, "sibsp": 0, "parch": 2, "fare": 23.0},
                "expected": "Hayatta kalır"
            },
            {
                "name": "👴 Yaşlı Erkek (3. Sınıf)",
                "data": {"pclass": 3, "sex": "male", "age": 65, "sibsp": 0, "parch": 0, "fare": 7.75},
                "expected": "Hayatta kalmaz"
            }
        ]
        
        print("🎭 Farklı yolcu senaryoları test ediliyor...")
        
        for scenario in scenarios:
            print(f"\n{scenario['name']}:")
            print(f"   📝 Veri: {scenario['data']}")
            print(f"   🎯 Beklenen: {scenario['expected']}")
            
            try:
                response = requests.post(
                    "http://localhost:5000/predict", 
                    json=scenario['data'], 
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    prediction = data.get('prediction_text', 'N/A')
                    probability = data.get('probability', 0)
                    
                    # Doğruluk kontrolü
                    is_correct = prediction.lower() == scenario['expected'].lower()
                    result_icon = "✅" if is_correct else "⚠️"
                    
                    print(f"   {result_icon} Tahmin: {prediction} (Olasılık: {probability:.3f})")
                    
                    if not is_correct:
                        print(f"   💭 Not: Beklenen '{scenario['expected']}' ama '{prediction}' alındı")
                else:
                    print(f"   ❌ API hatası: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Hata: {e}")
        
        print("\n✅ Demo senaryoları tamamlandı!")
        return True
    
    def cleanup(self):
        """Temizlik işlemleri"""
        print(f"\n{'='*60}")
        print("🧹 Temizlik işlemleri...")
        
        # API process'ini sonlandır
        if self.api_process:
            try:
                self.api_process.terminate()
                self.api_process.wait(timeout=5)
                print("✅ API process sonlandırıldı")
            except:
                try:
                    self.api_process.kill()
                    print("⚠️  API process zorla sonlandırıldı")
                except:
                    print("❌ API process sonlandırılamadı")
    
    def run_full_demo(self):
        """Tam demo'yu çalıştırır"""
        print("🎬 Titanic Model Deployment Demo")
        print("Bu demo, model eğitiminden API dağıtımına kadar tüm süreci gösterir.")
        print(f"{'='*60}")
        
        try:
            # Tüm adımları sırasıyla çalıştır
            steps = [
                self.step_1_setup,
                self.step_2_train_model,
                self.step_3_test_predictor,
                self.step_4_start_api,
                self.step_5_test_api,
                self.step_6_demo_scenarios
            ]
            
            for step in steps:
                if not step():
                    print("\n❌ Demo başarısız oldu!")
                    return False
                
                # Kısa bekleme
                time.sleep(1)
            
            print(f"\n{'='*60}")
            print("🎉 Demo başarıyla tamamlandı!")
            print("💡 API hala çalışıyor. Test etmek için:")
            print("   curl http://localhost:5000/health")
            print("   python test_api.py")
            print("📚 Detaylı bilgi için: KULLANIM_REHBERI.md")
            print(f"{'='*60}")
            
            return True
            
        except KeyboardInterrupt:
            print("\n⏹️  Demo kullanıcı tarafından durduruldu")
            return False
        
        except Exception as e:
            print(f"\n❌ Beklenmeyen hata: {e}")
            return False
        
        finally:
            self.cleanup()


def main():
    """Ana fonksiyon"""
    demo = DemoRunner()
    
    try:
        success = demo.run_full_demo()
        return success
    except KeyboardInterrupt:
        print("\n👋 Demo durduruldu. Temizlik yapılıyor...")
        demo.cleanup()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)