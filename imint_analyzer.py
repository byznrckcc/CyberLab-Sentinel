import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
# Önceki adımda yazdığımız görünmezlik altyapısını projeye dahil ediyoruz
from connection_manager import guvenli_istek_at, gizlilik_kontrolu_ve_baslangic

def rasyonel_cevir(v):
    """EXIF derece/dakika/saniye formatını ondalık dereceye (Decimal Degree) çevirir."""
    try:
        derece = float(v[0][0]) / float(v[0][1]) if isinstance(v[0], tuple) else float(v[0])
        dakika = float(v[1][0]) / float(v[1][1]) if isinstance(v[1], tuple) else float(v[1])
        saniye = float(v[2][0]) / float(v[2][1]) if isinstance(v[2], tuple) else float(v[2])
        return derece + (dakika / 60.0) + (saniye / 3600.0)
    except ZeroDivisionError:
        return 0.0
    except Exception as e:
        print(f"[-] Koordinat dönüştürme hatası: {e}")
        return None

def exif_analiz_et(gorsel_yolu):
    """Görselin tüm metadata ve cihaz bilgilerini ayıklar."""
    if not os.path.exists(gorsel_yolu):
        print(f"[-] Hata: Belirtilen görsel bulunamadı: {gorsel_yolu}")
        return None

    try:
        gorsel = Image.open(gorsel_yolu)
        exif_data = gorsel._getexif()
        
        if not exif_data:
            print("[-] Bilgi: Görselde herhangi bir EXIF metadatası bulunmuyor (Sosyal medya tarafından silinmiş veya cihaz kaydetmemiş olabilir).")
            return None
            
        ayiklanmis_exif = {}
        for tag_id, veri in exif_data.items():
            tag_adi = TAGS.get(tag_id, tag_id)
            ayiklanmis_exif[tag_adi] = veri
        return ayiklanmis_exif
    except Exception as e:
        print(f"[-] Metadata okunurken kritik hata: {e}")
        return None

def gps_koordinat_coz(exif_verisi):
    """EXIF içindeki GPS ham verilerini enlem ve boylama dönüştürür."""
    if not exif_verisi or 'GPSInfo' not in exif_verisi:
        print("[-] Bilgi: Görselde gizli GPS/Konum verisi tespit edilemedi.")
        return None
        
    gps_bilgisi = {}
    for key in exif_verisi['GPSInfo'].keys():
        decode_et = GPSTAGS.get(key, key)
        gps_bilgisi[decode_et] = exif_verisi['GPSInfo'][key]
        
    try:
        enlem = gps_bilgisi.get('GPSLatitude')
        enlem_ref = gps_bilgisi.get('GPSLatitudeRef')
        boylam = gps_bilgisi.get('GPSLongitude')
        boylam_ref = gps_bilgisi.get('GPSLongitudeRef')

        if enlem and boylam:
            lat = rasyonel_cevir(enlem)
            lon = rasyonel_cevir(boylam)
            
            if lat is None or lon is None:
                return None

            if enlem_ref != 'N': lat = -lat
            if boylam_ref != 'E': lon = -lon
            
            return lat, lon
    except Exception as e:
        print(f"[-] GPS çözümlenirken hata: {e}")
        return None

def tor_uzerinden_adres_bul(lat, lon):
    """
    OpenStreetMap API'sini kullanarak koordinatları Tor üzerinden fiziksel adrese dönüştürür (Reverse Geocoding).
    Bu işlem tamamen anonim gerçekleşir.
    """
    print("[*] Koordinatların fiziksel adresi Tor ağı üzerinden sorgulanıyor...")
    url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}"
    
    response = guvenli_istek_at(url)
    if response and response.status_code == 200:
        veri = response.json()
        return veri.get('display_name', 'Adres detayları çözülemedi.')
    else:
        return "Adres sorgusu başarısız (Bağlantı hatası veya engel)."

def imint_operasyonu_baslat(gorsel_adi):
    print("\n" + "="*50)
    print("🎯 IMINT (GÖRÜNTÜ İSTİHBARATI) OPERASYONU BAŞLATILDI")
    print("="*50)
    
    # Adım 1: Görsel metadatalarını oku
    exif_verileri = exif_analiz_et(gorsel_adi)
    if not exif_verileri:
        return
        
    # Teknik analiz detaylarını yazdır
    print(f"[+] Cihaz Markası: {exif_verileri.get('Make', 'Bilinmiyor')}")
    print(f"[+] Cihaz Modeli: {exif_verileri.get('Model', 'Bilinmiyor')}")
    print(f"[+] Çekim Yazılımı: {exif_verileri.get('Software', 'Bilinmiyor')}")
    print(f"[+] Çekim Tarihi/Saati: {exif_verileri.get('DateTime', 'Bilinmiyor')}")
    
    # Adım 2: GPS Koordinatlarını çöz
    koordinatlar = gps_koordinat_coz(exif_verileri)
    if koordinatlar:
        lat, lon = koordinatlar
        print(f"[+] GPS Verisi Tespit Edildi!")
        print(f"📍 Koordinatlar: {lat}, {lon}")
        print(f"🔗 Google Maps: https://www.google.com/maps?q={lat},{lon}")
        
        # Adım 3: Tor üzerinden adresi sorgula
        adres = tor_uzerinden_adres_bul(lat, lon)
        print(f"🏠 Tespit Edilen Fiziksel Adres: {adres}")
    else:
        print("[-] Görselde konum bilgisi bulunamadı.")
    print("="*50 + "\n")

if __name__ == "__main__":
    # Güvenlik duvarımızı doğrulamadan işleme başlamıyoruz
    if gizlilik_kontrolu_ve_baslangic():
        # Test etmek için klasördeki bir görsel adını yazabilirsin
        gorsel_dosyasi = "test.jpg" 
        imint_operasyonu_baslat(gorsel_dosyasi)
