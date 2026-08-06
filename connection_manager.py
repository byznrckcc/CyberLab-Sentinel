import sys
import os
import random
import time
import requests

# Host modu kullandığımız için localhost üzerinden tünelliyoruz
TOR_PROXY_ENV = os.getenv('TOR_PROXY', 'socks5h://127.0.0.1:9050')

TOR_PROXIES = {
    'http': TOR_PROXY_ENV,
    'https': TOR_PROXY_ENV
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

# Tor üzerinden sorgulayabileceğimiz alternatif, adli bilişim uyumlu servisler
IP_SORGULAMA_SERVISLERI = [
    'https://api.ipify.org?format=json',
    'https://ident.me/json',
    'https://ipinfo.io/json'
]

def rastgele_user_agent_al():
    return random.choice(USER_AGENTS)

def guvenli_istek_at(url, params=None):
    headers = {
        'User-Agent': rastgele_user_agent_al(),
        'Accept': 'application/json, text/plain, */*',
        'Connection': 'keep-alive'
    }
    try:
        # Zaman aşımını esnetiyoruz ki Tor devresi kurulurken paketleri yakalayabilsin
        response = requests.get(url, headers=headers, params=params, proxies=TOR_PROXIES, timeout=25)
        return response
    except Exception as e:
        print(f"[-] Rota hatası ({url.split('?')[0]}): {e}")
        return None

def gercek_ip_nedir():
    try:
        response = requests.get('https://api.ipify.org?format=json', timeout=5)
        return response.json().get('ip')
    except Exception:
        return "IP Alınamadı"

def gizlilik_kontrolu_ve_baslangic():
    print("[*] Gelişmiş Gizlilik Duvarı Başlatılıyor (HOST NETWORK MODE)...")
    
    gercek_ip = gercek_ip_nedir()
    print(f"[*] Kali Fiziksel IP Adresi: {gercek_ip}")
    
    max_deneme = 10
    tor_ip = None
    
    for deneme in range(1, max_deneme + 1):
        # Her denemede alternatif bir servisi test ederek ağ engellerini baypas ediyoruz
        test_servisi = IP_SORGULAMA_SERVISLERI[(deneme - 1) % len(IP_SORGULAMA_SERVISLERI)]
        print(f"[*] Tor tüneli test ediliyor (Deneme {deneme}/{max_deneme}) -> Hedef: {test_servisi.split('//')[1].split('/')[0]}...")
        
        response = guvenli_istek_at(test_servisi)
        
        if response is not None:
            try:
                # Farklı API çıktı formatlarını desteklemek için esnek JSON okuma
                json_data = response.json()
                tor_ip = json_data.get('ip') or json_data.get('ip_addr')
                if tor_ip:
                    break
            except Exception:
                pass
        
        print(f"[-] Tor tüneli el sıkışması tamamlanamadı. 4 saniye sonra sonraki düğüm denenecek...")
        time.sleep(4)
        
    if tor_ip is None:
        print("[CRITICAL ERROR] GİZLİLİK SAĞLANAMADI!")
        print(f"[-] Fiziksel ağ geçidi Tor paketlerini engelliyor. Güvenliğiniz için sistem kilitlendi.")
        sys.exit(1)
        
    if gercek_ip != "IP Alınamadı" and gercek_ip == tor_ip:
        print("[WARNING] SIZINTI TESPİT EDİLDİ! Gerçek IP maskelenemedi.")
        sys.exit(1)
        
    print("[+] GÜVENLİK DUVARI AKTİF!")
    print(f"[+] Maskelenmiş Yeni IP Adresiniz (Tor): {tor_ip}")
    print("[+] İnternet ayak iziniz başarıyla gizlendi. İşlem güvenli.\n")
    return True

if __name__ == "__main__":
    gizlilik_kontrolu_ve_baslangic()