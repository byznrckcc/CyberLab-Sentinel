import os
from flask import Flask, render_template, request, jsonify
from connection_manager import gizlilik_kontrolu_ve_baslangic
from imint_analyzer import exif_analiz_et, gps_koordinat_coz, tor_uzerinden_adres_bul
from breach_analyzer import sızınti_sorgula
# Yeni analiz dosyamızı dahil ediyoruz:
from log_analyzer import ham_log_analiz_et

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

app.secret_key = os.urandom(24)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analiz', methods=['POST'])
def analiz_et():
    # 1. SENARYO: Görsel (IMINT) Analizi
    if 'gorsel' in request.files and request.files['gorsel'].filename != '':
        dosya = request.files['gorsel']
        dosya_yolu = os.path.join(app.config['UPLOAD_FOLDER'], dosya.filename)
        dosya.save(dosya_yolu)
        
        exif_verileri = exif_analiz_et(dosya_yolu)
        cihaz_bilgisi = "Bilinmiyor"
        tarih = "Bilinmiyor"
        adres = None
        harita_linki = None
        
        if exif_verileri:
            cihaz_marka = exif_verileri.get('Make', '')
            cihaz_model = exif_verileri.get('Model', '')
            cihaz_bilgisi = f"{cihaz_marka} {cihaz_model}".strip() or "Bilinmiyor"
            tarih = exif_verileri.get('DateTime', 'Bilinmiyor')
            
            koordinatlar = gps_koordinat_coz(exif_verileri)
            if koordinatlar:
                lat, lon = koordinatlar
                harita_linki = f"https://www.google.com/maps?q={lat},{lon}"
                adres = tor_uzerinden_adres_bul(lat, lon)
        
        return jsonify({
            'status': 'success',
            'tip': 'imint',
            'cihaz': cihaz_bilgisi,
            'tarih': tarih,
            'adres': adres if adres else "Görselde EXIF konum verisi bulunamadı.",
            'harita_linki': harita_linki
        })
        
    # 2. SENARYO: Dijital Kimlik / Sızıntı Analizi
    hedef_veri = request.form.get('hedef')
    if hedef_veri:
        breach_sonuc = sızınti_sorgula(hedef_veri)
        if breach_sonuc:
            return jsonify({
                'status': 'success',
                'tip': 'breach',
                'hedef': breach_sonuc['hedef'],
                'sızıntı_sayısı': breach_sonuc['sızıntı_sayısı'],
                'detaylar': breach_sonuc['detaylar'],
                'risk_skoru': breach_sonuc['risk_skoru']
            })
            
    return jsonify({'status': 'error', 'message': 'Lütfen bir işlem seçin.'})

# 3. SENARYO: Ham Giriş Logu ve Adli Profilleme Rotaları
@app.route('/log_analiz', methods=['POST'])
def log_analiz_et():
    ham_veri = request.form.get('ham_log')
    if not ham_veri:
        return jsonify({'status': 'error', 'message': 'Lütfen analiz edilecek ham log verisini yapıştırın.'})
        
    analiz_sonuc = ham_log_analiz_et(ham_veri)
    return jsonify(analiz_sonuc)

if __name__ == '__main__':
    if gizlilik_kontrolu_ve_baslangic():
        app.run(host='127.0.0.1', port=5000, debug=True)