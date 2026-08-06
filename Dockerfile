# Hafif ve güvenli alpine tabanlı Python imajı kullanıyoruz
FROM python:3.11-alpine

# Sistemin gereksiz log tutmasını engelliyoruz (Anti-Forensics)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HISTFILE=/dev/null

WORKDIR /app

# Gerekli sistem kütüphanelerini kuruyoruz
RUN apk add --no-cache gcc musl-dev jpeg-dev zlib-dev libjpeg-turbo-dev

# Bağımlılıkları yüklüyoruz
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Proje dosyalarını kopyalıyoruz
COPY . .

# Güvenlik gereği uygulamayı root (en yetkili) kullanıcıyla değil, limitli bir kullanıcıyla çalıştırıyoruz
RUN adduser -D intelligence_user
USER intelligence_user

EXPOSE 5000

CMD ["python", "app.py"]