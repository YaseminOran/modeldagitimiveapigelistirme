# 🚀 Model Dağıtımı ve API Geliştirme

Bu proje, basit bir makine öğrenmesi modelinin nasıl dağıtılacağını ve API olarak sunulacağını adım adım öğretir.

## 🎯 Öğreneceğiniz Konular

1. **Basit Model Geliştirme** - Titanic veri seti ile hayatta kalma tahmini
2. **Flask API Oluşturma** - REST API ile model servisi
3. **Docker Containerization** - Uygulamayı konteyner içinde çalıştırma
4. **API Testi** - Curl ve Python ile API test etme

## 📁 Proje Yapısı

```
ornek_5/
├── src/
│   ├── model.py              # Model eğitimi ve kaydetme
│   ├── api.py                # Flask API uygulaması
│   └── predict.py            # Tahmin fonksiyonları
├── data/
│   └── sample_data.json      # Örnek test verileri
├── models/
│   └── titanic_model.pkl     # Eğitilmiş model
├── Dockerfile                # Docker konfigürasyonu
├── requirements.txt          # Python bağımlılıkları
├── docker-compose.yml        # Docker Compose konfigürasyonu
└── README.md                 # Bu dosya
```

## 🚀 Hızlı Başlangıç

### 1. Model Eğitimi
```bash
python src/model.py
```

### 2. API'yi Başlatma
```bash
python src/api.py
```

### 3. Test Etme
```bash
# Basit test
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"pclass": 3, "sex": "male", "age": 22, "sibsp": 1, "parch": 0, "fare": 7.25}'
```

## 📋 Adım Adım Rehber

### Adım 1: Model Geliştirme
1. Titanic veri setini yükle
2. Basit veri temizleme
3. Random Forest modeli eğit
4. Modeli kaydet

### Adım 2: Flask API
1. Flask uygulaması oluştur
2. /predict endpoint'i ekle
3. Model yükle ve tahmin yap
4. JSON response döndür

### Adım 3: Docker ile Dağıtım
1. Dockerfile oluştur
2. Container build et
3. Container çalıştır
4. API'yi test et

## 🐳 Docker Kullanımı

### Docker Build
```bash
docker build -t titanic-api .
```

### Docker Run
```bash
docker run -p 5000:5000 titanic-api
```

### Docker Compose
```bash
docker-compose up
```

## 🧪 API Testleri

### Örnek Requests

**Survivor (Hayatta Kalan):**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"pclass": 1, "sex": "female", "age": 29, "sibsp": 0, "parch": 0, "fare": 211.3375}'
```

**Non-Survivor (Hayatta Kalmayan):**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"pclass": 3, "sex": "male", "age": 22, "sibsp": 1, "parch": 0, "fare": 7.25}'
```

## 📊 API Endpoints

### POST /predict
Yolcu bilgileri ile hayatta kalma tahmini yapar.

**Request Body:**
```json
{
  "pclass": 3,      // Yolcu sınıfı (1, 2, 3)
  "sex": "male",    // Cinsiyet ("male", "female")
  "age": 22,        // Yaş
  "sibsp": 1,       // Kardeş/eş sayısı
  "parch": 0,       // Ebeveyn/çocuk sayısı
  "fare": 7.25      // Bilet ücreti
}
```

**Response:**
```json
{
  "prediction": 0,           // 0: Hayatta kalmayan, 1: Hayatta kalan
  "probability": 0.23,       // Hayatta kalma olasılığı
  "status": "success"
}
```

### GET /health
API'nin çalışma durumunu kontrol eder.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true
}
```

## 🛠️ Geliştirme

### Yeni Özellik Ekleme
1. `src/model.py` - Model geliştirme
2. `src/api.py` - API endpoint'leri
3. `tests/` - Test dosyaları ekle

### Production Hazırlık
- Gunicorn web server kullanın
- Nginx reverse proxy ekleyin
- Monitoring ve logging ekleyin
- Environment variables kullanın

---

**💡 Bu basit örnek ile ML modellerinizi API olarak nasıl sunacağınızı öğreneceksiniz!**