#!/usr/bin/env python3
"""
API Test Script
API'nin tüm endpoint'lerini test eder
"""

import requests
import json
import time
import sys


class APITester:
    """API test sınıfı"""
    
    def __init__(self, base_url='http://localhost:5000'):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
    
    def test_endpoint(self, name, method, endpoint, data=None, expected_status=200):
        """Tek bir endpoint'i test eder"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=data)
            else:
                raise ValueError(f"Desteklenmeyen method: {method}")
            
            # Sonucu kaydet
            result = {
                'name': name,
                'method': method,
                'endpoint': endpoint,
                'status_code': response.status_code,
                'expected_status': expected_status,
                'success': response.status_code == expected_status,
                'response_time': response.elapsed.total_seconds(),
                'response_data': response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            }
            
            self.test_results.append(result)
            
            # Sonucu yazdır
            status_icon = "✅" if result['success'] else "❌"
            print(f"{status_icon} {name}: {response.status_code} ({result['response_time']:.3f}s)")
            
            if not result['success']:
                print(f"   Beklenen: {expected_status}, Alınan: {response.status_code}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            result = {
                'name': name,
                'method': method,
                'endpoint': endpoint,
                'error': str(e),
                'success': False
            }
            self.test_results.append(result)
            print(f"❌ {name}: Bağlantı hatası - {e}")
            return result
        
        except Exception as e:
            result = {
                'name': name,
                'method': method,
                'endpoint': endpoint,
                'error': str(e),
                'success': False
            }
            self.test_results.append(result)
            print(f"❌ {name}: Hata - {e}")
            return result
    
    def run_all_tests(self):
        """Tüm testleri çalıştırır"""
        print("🧪 API Testleri Başlıyor...")
        print("=" * 50)
        
        # Test 1: Ana sayfa
        self.test_endpoint(
            "Ana Sayfa",
            "GET",
            "/"
        )
        
        # Test 2: Sağlık kontrolü
        self.test_endpoint(
            "Sağlık Kontrolü",
            "GET",
            "/health"
        )
        
        # Test 3: Model bilgileri
        self.test_endpoint(
            "Model Bilgileri",
            "GET",
            "/model-info"
        )
        
        # Test 4: Örnek veriler
        self.test_endpoint(
            "Örnek Veriler",
            "GET",
            "/sample"
        )
        
        # Test 5: Hayatta kalan tahmini
        survivor_data = {
            "pclass": 1,
            "sex": "female",
            "age": 29,
            "sibsp": 0,
            "parch": 0,
            "fare": 211.3375
        }
        
        result = self.test_endpoint(
            "Hayatta Kalan Tahmini",
            "POST",
            "/predict",
            survivor_data
        )
        
        if result['success'] and 'response_data' in result:
            prediction = result['response_data'].get('prediction')
            if prediction == 1:
                print("   ✅ Doğru tahmin: Hayatta kalır")
            else:
                print("   ⚠️  Beklenmeyen tahmin: Hayatta kalmaz")
        
        # Test 6: Hayatta kalmayan tahmini
        non_survivor_data = {
            "pclass": 3,
            "sex": "male",
            "age": 22,
            "sibsp": 1,
            "parch": 0,
            "fare": 7.25
        }
        
        result = self.test_endpoint(
            "Hayatta Kalmayan Tahmini",
            "POST",
            "/predict",
            non_survivor_data
        )
        
        if result['success'] and 'response_data' in result:
            prediction = result['response_data'].get('prediction')
            if prediction == 0:
                print("   ✅ Doğru tahmin: Hayatta kalmaz")
            else:
                print("   ⚠️  Beklenmeyen tahmin: Hayatta kalır")
        
        # Test 7: Hatalı veri - eksik alan
        invalid_data = {
            "pclass": 1,
            "sex": "female"
            # Diğer alanlar eksik
        }
        
        self.test_endpoint(
            "Hatalı Veri (Eksik Alan)",
            "POST",
            "/predict",
            invalid_data,
            expected_status=400
        )
        
        # Test 8: Hatalı veri - geçersiz değer
        invalid_data2 = {
            "pclass": 5,  # Geçersiz sınıf
            "sex": "female",
            "age": 29,
            "sibsp": 0,
            "parch": 0,
            "fare": 100
        }
        
        self.test_endpoint(
            "Hatalı Veri (Geçersiz Değer)",
            "POST",
            "/predict",
            invalid_data2,
            expected_status=400
        )
        
        # Test 9: Olmayan endpoint
        self.test_endpoint(
            "Olmayan Endpoint",
            "GET",
            "/nonexistent",
            expected_status=404
        )
        
        print("=" * 50)
        self.print_summary()
    
    def print_summary(self):
        """Test özetini yazdırır"""
        total_tests = len(self.test_results)
        successful_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - successful_tests
        
        print(f"📊 Test Özeti:")
        print(f"   Toplam Test: {total_tests}")
        print(f"   Başarılı: {successful_tests}")
        print(f"   Başarısız: {failed_tests}")
        print(f"   Başarı Oranı: {(successful_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n❌ Başarısız Testler:")
            for result in self.test_results:
                if not result['success']:
                    print(f"   - {result['name']}: {result.get('error', 'Bilinmeyen hata')}")
        
        # Performans istatistikleri
        response_times = [r['response_time'] for r in self.test_results if 'response_time' in r]
        if response_times:
            avg_time = sum(response_times) / len(response_times)
            max_time = max(response_times)
            print(f"\n⏱️  Performans:")
            print(f"   Ortalama Response Time: {avg_time:.3f}s")
            print(f"   En Yavaş Response: {max_time:.3f}s")
    
    def check_api_availability(self):
        """API'nin çalışıp çalışmadığını kontrol eder"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False


def main():
    """Ana fonksiyon"""
    print("🚀 Titanic API Test Script")
    print("=" * 50)
    
    # API URL'i
    api_url = "http://localhost:5000"
    
    # Test aracını oluştur
    tester = APITester(api_url)
    
    # API'nin çalışıp çalışmadığını kontrol et
    print(f"🔍 API kontrolü: {api_url}")
    
    if not tester.check_api_availability():
        print("❌ API'ye bağlanılamıyor!")
        print("💡 Önce API'yi başlatın: python src/api.py")
        return False
    
    print("✅ API çalışıyor, testler başlıyor...\n")
    
    # Tüm testleri çalıştır
    tester.run_all_tests()
    
    # Sonuçları JSON olarak kaydet
    with open('test_results.json', 'w', encoding='utf-8') as f:
        json.dump(tester.test_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Test sonuçları 'test_results.json' dosyasına kaydedildi.")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)