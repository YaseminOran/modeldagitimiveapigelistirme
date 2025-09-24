# Titanic API Docker Container
FROM python:3.11-slim

# Çalışma dizinini ayarla
WORKDIR /app

# Sistem güncellemesi ve gerekli paketleri yükle
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python bağımlılıklarını kopyala ve yükle
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodlarını kopyala
COPY src/ ./src/
COPY data/ ./data/

# Models dizinini oluştur (model eğitimi için)
RUN mkdir -p models

# Port 5000'i expose et
EXPOSE 5000

# Çalışma dizinini ayarla
ENV PYTHONPATH=/app

# Health check ekle
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Modeli eğit ve API'yi başlat
CMD ["sh", "-c", "python src/model.py && python src/api.py"]