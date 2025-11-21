# WhatsApp Sohbet Analizörü — Hızlı, Güçlü, Etkileşimli

Bu proje, WhatsApp sohbet dışa aktarımlarınızı (TXT) alıp anlamlı içgörülere dönüştüren bir analiz aracının prototipidir. Hedefimiz: "Tek tıkla sohbet analizi" — zaman serileri, kelime sıklıkları, emoji dağılımı ve kullanıcı bazlı metriklerle sohbetlerinizi hızlıca görselleştirmek.

Neler sunuyor?

- Etkileşimli web arayüzü (frontend) ile dinamik grafikler
- Zaman ölçeğini seçme (yıl/ay/gün/saat/dakika)
- Kullanıcı filtresi: tek bir katılımcının istatistiklerini görüntüleme
- Zaman serisi (line), kelime dağılımı (bar), emoji dağılımı (pie) ve mesaj uzunluğu (histogram)
- Backend API (FastAPI/Flask) — analiz hesaplamalarını JSON olarak döner

Hemen dene — öne çıkan kullanım senaryoları

- Hızlı özet: hangi kullanıcı en çok konuşuyor, en çok emoji kim kullanıyor?
- Kelime trendleri: belirli bir kelimenin zaman içindeki kullanımı
- Duygu/kelime proxy analizi: hakaret/sevgi sözcükleri oranı

Gizlilik ve güvenlik (kullanıcıya yönelik)

- Yüklediğiniz dosyalar varsayılan prototipte anlık olarak işlenir; sunucuya kalıcı olarak saklanmaz. Yine de gerçek kişilere ait hassas sohbetleri paylaşmamanızı öneririz.
- Kendi sunucunuzda çalıştırırken `.gitignore` ve çevre değişkenleri (örn. `FLASK_SECRET`) kullanarak gizli verileri ve sohbet dosyalarını repoya koymayın.
- Eğer örnek veri gerekiyorsa, anonimleştirilmiş veya sentetik (üretici) verilerle test edin.

Hızlı başlatma — kullanıcı dostu (yerelde deneme)

1) Backend (Python):

```powershell
# Ortam oluşturma ve bağımlılıklar
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Geliştirme için: (FastAPI/uvicorn örneği)
uvicorn web_api:app --reload --host 127.0.0.1 --port 8000
```

2) Frontend (örnek Vite + React prototipi):

```powershell
cd web_frontend
npm install
npm run dev
```

3) Deneme — tarayıcıda:

- Frontend çalışıyorsa `http://localhost:5173` (Vite) adresini açın.
- "Sohbet Dosyası Yükle" bölümünden `.txt` dosyanızı yükleyin ve analiz sonuçlarının görselleştirmesini izleyin.

Gizlilik hatırlatma (kullanıcıya):

- Yüklediğiniz dosyalar demo amaçlı anlık olarak işlenir; sunucuya kalıcı olarak kaydedilmez. Ancak hassas kişisel sohbetleri paylaşmamanızı tavsiye ederiz.
- Kendi sunucunuzda çalıştırırken, gizli anahtarları çevre değişkenlerinde saklayın (ör. `FLASK_SECRET`) ve `wp_datas/` gibi yerel dosya klasörlerini repoya eklemeyin.

Lisans

- Bu proje MIT lisansı ile yayımlanmıştır. Detaylar `LICENSE` dosyasında.

## Streamlit uygulamasını çalıştırma

Projeyi yerelde çalıştırmak için aşağıdaki adımları izleyin:

1. Sanal ortam oluşturun ve aktif edin:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

2. Gereksinimleri kurun:

```powershell
pip install -r requirements.txt
```

3. Streamlit uygulamasını başlatın:

```powershell
streamlit run web_sites/streamlit_app.py
# veya helper script ile:
.\run_streamlit.ps1
```

Bu, uygulamayı varsayılan tarayıcıda açacaktır. Sohbet dosyasını yükleyip analizleri görüntüleyin.
