# 🛡️ CyberLab Sentinel

> **Versiyon:** `v0.1.0` | **Durum:** `Aktif Geliştirme Aşamasında`

Kendi ev ağım ve kişisel cihazlarım üzerinde çalışan; log analizi, ağ gizliliği ve metadata güvenliği konularını uygulamalı olarak öğrenmek için geliştirdiğim bir siber güvenlik laboratuvarı projesi.

---

## 📋 İçindekiler
- [Proje Hakkında](#-proje-hakkında)
- [Özellikler](#-özellikler)
- [Sistem Mimarisi](#-sistem-mimarisi)
- [Kurulum & Çalıştırma](#-kurulum--çalıştırma)
- [Kullanım](#-kullanım)
- [Proje Yol Haritası (Roadmap)](#-proje-yol-haritası-roadmap)
- [Sorumluluk Reddi](#-sorumluluk-reddi)
- [Değişiklik Günlüğü (Changelog)](#-değişiklik-günlüğü-changelog)

---

## 🎯 Proje Hakkında

Bu proje, siber güvenlik alanında kendimi geliştirmek amacıyla **kendi ev ağım, kendi cihazlarım ve kendi verilerim** üzerinde denediğim bir öğrenme laboratuvarıdır. Amaç; gerçek dünyada kullanılan adli bilişim, ağ gizliliği ve metadata analizi tekniklerini, güvenli ve tamamen benim kontrolümdeki bir ortamda uygulamalı olarak anlamaktır.

Projede öğrenmeyi hedeflediğim konular:

1. **Ev Ağı Log Analizi:** Kendi router'ımın ve cihazlarımın erişim loglarını inceleyerek, ağ trafiğinin nasıl okunduğunu ve yorumlandığını öğrenmek (ör. hangi cihaz ne zaman bağlanmış, IPv6 subnet mantığı nasıl işler).
2. **Gizlilik ve Anonimlik Teknolojileri:** Tor ağ geçidi kurup kendi bağlantımın nasıl korunduğunu, IP sızıntısı (leak) kontrolünün nasıl yapıldığını pratikte görmek.
3. **Metadata / EXIF Farkındalığı:** Kendi çektiğim fotoğrafların EXIF verilerinde ne kadar bilgi (konum, cihaz vs.) saklandığını görüp bu konuda farkındalık kazanmak; gerekirse bu verileri temizlemek.
4. **Kimlik Sızıntısı Farkındalığı:** Kendi kullanıcı adım/e-postam bilinen veri ihlali veritabanlarında geçiyor mu diye (halka açık API'ler üzerinden) kontrol etmek.

> Bu proje bir üçüncü şahsı hedef almaz; tüm testler kendi cihazlarım, kendi ağım ve kendi verilerim üzerinde yapılmaktadır.

---

## ✨ Özellikler

- [x] **Kendi ağ loglarımı analiz eden modül:** Router/cihaz loglarını ayrıştırıp özetleyen basit bir log parser.
- [x] **Tor bağlantı kontrolü:** Sistem başlarken gerçek IP ile Tor çıkış IP'sini karşılaştırıp anonimlik durumunu doğrulayan modül.
- [x] **EXIF/metadata görüntüleyici:** Kendi fotoğraflarımdaki metadata'yı okuyup gösteren, isteğe bağlı temizleme yapan modül.
- [ ] **Kişisel veri ihlali kontrolü:** Kendi e-posta/kullanıcı adımı halka açık ihlal veritabanlarıyla karşılaştıran modül (geliştirme aşamasında).

---

## 🏗️ Sistem Mimarisi
**Teknolojiler:** `Python 3.x`, `Linux`, `Docker`

**Modüller:**

- `app.py` — Flask tabanlı basit web arayüzü, sonuçları terminal temalı bir panelde gösterir.
- `connection_manager.py` — Tor proxy bağlantısını kurar ve gerçek IP / Tor IP karşılaştırması yaparak anonimlik testini doğrular.
- `log_analyzer.py` — Kendi ağımdan aldığım CSV loglarını ayrıştırır, cihaz bazlı bağlantı özetleri çıkarır.
- `imint_analyzer.py` — Kendi görsellerimin EXIF verilerini okur, varsa GPS koordinatlarını okunabilir adrese çevirir.
- `breach_analyzer.py` — Kendi kullanıcı adım/e-postam için halka açık ihlal kontrol API'lerini sorgular.

---

## ⚙️ Kurulum & Çalıştırma

### Gereksinimler
- Python 3.10+
- Git

### Adım Adım Kurulum

1. **Repoyu klonlayın:**
```bash
   git clone https://github.com/kullanici/cyberlab-sentinel.git
   cd cyberlab-sentinel
```

2. **Sanal ortam oluşturun ve aktif edin:**
```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # venv\Scripts\activate   # Windows
```

3. **Bağımlılıkları yükleyin:**
```bash
   pip install -r requirements.txt
```

4. **Uygulamayı çalıştırın:**
```bash
   python main.py
```

---

## 🛠️ Kullanım

```bash
# Kendi log dosyamı analiz etme örneği
python main.py --config config.json --log ./data/my_router_log.csv
```

---

## 🗺️ Proje Yol Haritası (Roadmap)

- [x] Faz 1: Tor tüneli kurulumu ve anonimlik doğrulama testi
- [x] Faz 2: EXIF/metadata görüntüleme modülünün kurulması
- [x] Faz 3: Kendi ağ loglarımın ayrıştırılması ve özetlenmesi
- [ ] Faz 4: Kişisel veri ihlali kontrol modülünün tamamlanması
- [ ] Faz 5: Farklı log formatları (Apache, Nginx, Linux auth) desteği

---

## ⚠️ Sorumluluk Reddi

Bu proje eğitim amaçlı geliştirilmiştir ve yalnızca **kendi cihazlarım, kendi ağım ve kendi verilerim** üzerinde test edilmiştir. Bu araç, üçüncü şahısların rızası olmadan izlenmesi, konumlarının tespiti veya kimliklerinin deşifre edilmesi amacıyla kullanılmak üzere tasarlanmamıştır ve bu şekilde kullanılmamalıdır.

---

## 📝 Değişiklik Günlüğü (Changelog)

### [Unreleased]
- Yapılacak değişiklikler buraya eklenir.

### [0.1.0] - 2026-08-06
- İlk sürüm yayınlandı.
- Temel modüller ve dosya yapısı oluşturuldu.
