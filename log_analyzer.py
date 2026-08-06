import csv
import io
from collections import Counter
from datetime import datetime

def ham_log_analiz_et(ham_veri):
    """
    Ham CSV formatındaki giriş loglarını parse eder,
    cihaz, ağ ve zaman korelasyonu gerçekleştirerek adli analiz raporu üretir.
    """
    try:
        # Satır sonu uyumsuzluklarını gidermek için StringIO kullanıyoruz
        f = io.StringIO(ham_veri.strip())
        okuyucu = csv.DictReader(f)
        
        loglar = []
        for satir in okuyucu:
            # Sütun isimlerindeki olası boşlukları temizleyelim
            temiz_satir = {k.strip(): v.strip() for k, v in satir.items() if k is not None}
            loglar.append(temiz_satir)
            
        if not loglar:
            return {"status": "error", "message": "Geçerli bir log verisi bulunamadı."}
            
        cihazlar = []
        ipler = []
        ipv6_prefixler = []
        zaman_serisi = []
        is_windows = 0
        is_android = 0
        
        for log in loglar:
            cihaz_tanimi = log.get("Device Description", "Bilinmeyen Cihaz")
            ip = log.get("Ip", "")
            ts = log.get("Ts", "")
            
            cihazlar.append(cihaz_tanimi)
            ipler.append(ip)
            
            # Cihaz tipi sınıflandırma
            if "Windows" in cihaz_tanimi or "PC" in cihaz_tanimi:
                is_windows += 1
            if "Android" in cihaz_tanimi or "Phone" in cihaz_tanimi:
                is_android += 1
                
            # IPv6 alt ağ (subnet) tespiti (Aynı Wi-Fi kontrolü için ilk 4 blok)
            if ":" in ip:
                bloklar = ip.split(":")
                if len(bloklar) >= 4:
                    prefix = ":".join(bloklar[:4])
                    ipv6_prefixler.append(prefix)
            
            # Zaman damgası işleme
            if ts:
                try:
                    dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
                    zaman_serisi.append(dt)
                except ValueError:
                    pass

        # 1. Ortak Ağ Analizi (Aynı Wi-Fi tespiti)
        ortak_ag_durumu = "Bilinmiyor"
        if ipv6_prefixler:
            en_cok_tekrar_eden_prefix, adet = Counter(ipv6_prefixler).most_common(1)[0]
            oran = (adet / len(ipv6_prefixler)) * 100
            if oran > 50:
                ortak_ag_durumu = f"YÜKSEK İHTİMAL (%{oran:.1f} - Aynı Wi-Fi Bloğu: {en_cok_tekrar_eden_prefix}::/64)"
            else:
                ortak_ag_durumu = "Düşük (Farklı ağlardan bağlantılar mevcut)"
        
        # 2. Rutin ve Zaman Analizi
        en_aktif_saatler = "Belirlenemedi"
        if zaman_serisi:
            saatler = [dt.hour for dt in zaman_serisi]
            en_aktif_saat = Counter(saatler).most_common(1)[0][0]
            en_aktif_saatler = f"{en_aktif_saat:02d}:00 - {(en_aktif_saat+1):02d}:00 arası"
            
        # En eski ve en yeni hareketler
        kronolojik = sorted(zaman_serisi)
        ilk_hareket = kronolojik[0].strftime("%Y-%m-%d %H:%M") if kronolojik else "Mevcut Değil"
        son_hareket = kronolojik[-1].strftime("%Y-%m-%d %H:%M") if kronolojik else "Mevcut Değil"

        # Bulguları derle
        bulgular = {
            "status": "success",
            "toplam_baglantı_kaydı": len(loglar),
            "tekil_cihaz_sayısı": len(set(cihazlar)),
            "tespit_edilen_cihazlar": list(set(cihazlar)),
            "windows_baglantı_sayısı": is_windows,
            "android_baglantı_sayısı": is_android,
            "ortak_ev_agi_durumu": ortak_ag_durumu,
            "en_aktif_zaman_dilimi": en_aktif_saatler,
            "ilk_baglantı_tarihi": ilk_hareket,
            "son_baglantı_tarihi": son_hareket,
            "risk_skoru": "YÜKSEK" if len(set(cihazlar)) > 3 else "ORTA"
        }
        
        return bulgular

    except Exception as e:
        return {"status": "error", "message": f"Log analizi başarısız oldu: {str(e)}"}
