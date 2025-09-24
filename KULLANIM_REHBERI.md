# 📚 Ornek_5 Kullanım Rehberi - Adım Adım

Bu rehber, model dağıtımı ve API geliştirme konularını sıfırdan öğretmek için hazırlanmıştır.

## 🎯 Ne Öğreneceğiz?

1. **Model Geliştirme** - Basit ML modeli oluşturma
2. **API Geliştirme** - Flask ile REST API
3. **Docker** - Konteynerleştirme
4. **Test Etme** - API testleri

---

## 📋 Adım 1: Kurulum

### 1.1 Sanal Ortam Oluşturma
```bash
# Proje dizinine git
cd ornek_5

# Sanal ortam oluştur
python -m venv api_env

# Sanal ortamı aktif et
# MacOS/Linux:
source api_env/bin/activate
# Windows:
# venv\Scripts\activate
```

### 1.2 Kütüphaneleri Yükleme
```bash
pip install -r requirements.txt
```

**Neyi yüklediğimiz?**
- `flask`: Web API framework'ü
- `pandas`: Veri işleme
- `scikit-learn`: Makine öğrenmesi
- `seaborn`: Veri seti
- `joblib`: Model kaydetme

---

## 📋 Adım 2: Model Eğitimi

### 2.1 Modeli Eğit
```bash
python src/model.py
```

**Ne oluyor?**
1. Titanic veri seti indiriliyor
2. Veri temizleniyor
3. Random Forest modeli eğitiliyor
4. Model `models/titanic_model.pkl` dosyasına kaydediliyor

### 2.2 Çıktıları İncele
```bash
# Model dosyası oluştu mu?
ls models/

# Model bilgilerini gör
cat models/model_info.json
```

**Beklenen çıktı:**
```
✅ Veri yüklendi. Boyut: (891, 15)
✅ Temizleme tamamlandı. Final boyut: (714, 7)
✅ Model eğitimi tamamlandı!
📊 Test Accuracy: 0.8251
```

---

## 📋 Adım 3: API Geliştirme

### 3.1 API'yi Başlat
```bash
python src/api.py
```

**Ne oluyor?**
1. Model yükleniyor
2. Flask web servisi başlatılıyor
3. 5 farklı endpoint hazırlanıyor

### 3.2 API'yi Test Et

**Yeni terminal aç** ve testleri çalıştır:

#### Test 1: Sistem Durumu
```bash
curl http://localhost:5000/health
```

#### Test 2: Hayatta Kalan Örneği
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"pclass": 1, "sex": "female", "age": 29, "sibsp": 0, "parch": 0, "fare": 211.3375}'
```

#### Test 3: Hayatta Kalmayan Örneği
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"pclass": 3, "sex": "male", "age": 22, "sibsp": 1, "parch": 0, "fare": 7.25}'
```

#### Test 4: Örnek Verileri Gör
```bash
curl http://localhost:5000/sample
```

**Beklenen çıktılar:**
- Test 1: `{"status": "healthy", "model_loaded": true}`
- Test 2: `{"prediction": 1, "probability": 0.89, "prediction_text": "Hayatta kalır"}`
- Test 3: `{"prediction": 0, "probability": 0.23, "prediction_text": "Hayatta kalmaz"}`

---

## 📋 Adım 4: Docker ile Dağıtım

### 4.1 Docker Image Oluştur
```bash
docker build -t titanic-api .
```

**Ne oluyor?**
1. Python 3.11 base image kullanılıyor
2. Bağımlılıklar yükleniyor
3. Kodlar kopyalanıyor
4. Port 5000 açılıyor

### 4.2 Container Çalıştır
```bash
docker run -p 5000:5000 titanic-api
```

### 4.3 Docker Compose ile Çalıştır
```bash
# Detached modda çalıştır
docker-compose up -d

# Logları izle
docker-compose logs -f

# Durdur
docker-compose down
```

---

## 📋 Adım 5: Kapsamlı Test

### 5.1 Python ile Test
```python
import requests

# API endpoint
url = 'http://localhost:5000/predict'

# Test verisi
data = {
    "pclass": 1,
    "sex": "female", 
    "age": 25,
    "sibsp": 0,
    "parch": 0,
    "fare": 100.0
}

# Request gönder
response = requests.post(url, json=data)
print(response.json())
```

### 5.2 Farklı Senaryoları Test Et

#### Senaryo 1: Zengin Kadın (Hayatta Kalır)
```json
{
  "pclass": 1,
  "sex": "female",
  "age": 29,
  "sibsp": 0,
  "parch": 0,
  "fare": 211.3375
}
```

#### Senaryo 2: Fakir Erkek (Hayatta Kalmaz)
```json
{
  "pclass": 3,
  "sex": "male",
  "age": 22,
  "sibsp": 1,
  "parch": 0,
  "fare": 7.25
}
```

#### Senaryo 3: Çocuklu Anne (Hayatta Kalır)
```json
{
  "pclass": 2,
  "sex": "female",
  "age": 30,
  "sibsp": 0,
  "parch": 2,
  "fare": 23.0
}
```

---

## 🔧 Gelişmiş Özellikler

### 1. Nginx ile Reverse Proxy
```bash
# Nginx ile birlikte çalıştır
docker-compose --profile with-nginx up
```

### 2. Production Deployment
```bash
# Gunicorn ile çalıştır
gunicorn --bind 0.0.0.0:5000 --workers 4 src.api:app
```

### 3. Monitoring
```bash
# Container durumunu izle
docker stats

# API loglarını izle
docker-compose logs -f titanic-api
```

---

## 🧪 Alıştırmalar

### Alıştırma 1: Yeni Endpoint Ekle
`/stats` endpoint'i ekleyin:
- Model istatistiklerini dönsün
- Kaç tahmin yapıldığını saysın

### Alıştırma 2: Batch Prediction
Birden fazla yolcu için tahmin yapan endpoint:
```json
{
  "passengers": [
    {"pclass": 1, "sex": "female", ...},
    {"pclass": 3, "sex": "male", ...}
  ]
}
```

### Alıştırma 3: Model Güncelleme
Yeni model yükleme endpoint'i:
- `POST /update-model`
- Yeni model dosyası upload et

---

## 📊 Performans Değerlendirmesi

### Model Performansı
- **Accuracy**: ~82%
- **Features**: 6 temel özellik
- **Model**: Random Forest

### API Performansı
- **Response Time**: <100ms
- **Throughput**: 100+ req/sec
- **Memory**: ~150MB

---

## 🚨 Sorun Giderme

### Problem 1: Model Yüklenmiyor
```bash
# Model dosyası var mı?
ls models/titanic_model.pkl

# Tekrar eğit
python src/model.py
```

### Problem 2: API Bağlantı Hatası
```bash
# Port kullanımda mı?
lsof -i :5000

# Farklı port kullan
python src/api.py --port 5001
```

### Problem 3: Docker Build Hatası
```bash
# Cache temizle
docker system prune

# Tekrar build et
docker build --no-cache -t titanic-api .
```

---

## 🎓 Öğrenilen Konular Özeti

✅ **Model Geliştirme**
- Veri hazırlama
- Model eğitimi
- Model kaydetme

✅ **API Geliştirme**
- Flask framework
- REST endpoints
- JSON handling
- Error handling

✅ **Docker**
- Dockerfile yazımı
- Image build
- Container çalıştırma
- Docker Compose

✅ **Test**
- API testleri
- Curl komutları
- Python requests

---

**🎉 Tebrikler! Artık ML modellerinizi API olarak dağıtabilirsiniz!**