import pandas as pd
import re
from collections import Counter
import warnings

# Bu modüllerin kendi projenizde mevcut olduğunu varsayıyoruz.
# Eğer yoksa, bunları basit Python listeleri olarak tanımlayabilirsiniz.
import hakaretler
import sevgi_sozcukleri
import stop_words

# Uyarıları bastırmak için
warnings.filterwarnings("ignore", category=UserWarning)

class WhatsappAnalizi:
    """
    Bir WhatsApp sohbet dışa aktarım dosyasını (.txt) analiz etmek için tasarlanmış sınıf.

    Kullanım:
        analiz = WhatsappAnalizi("sohbet.txt")
        kullanici_istatistikleri = analiz.kullanici_analizi()
        print(kullanici_istatistikleri)
    """
    def __init__(self, dosya_yolu):
        self.dosya_yolu = dosya_yolu
        
        # WhatsApp sistem mesajları listesi (sık kullanılanlar)
        self.sistem_mesajlari = [
            "medya dahil edilemedi", "media omitted", "görüntü dahil edilemedi", 
            "image omitted", "video dahil edilemedi", "video omitted", 
            "ses dahil edilemedi", "audio omitted", "bu mesaj silindi", 
            "this message was deleted", "güvenlik kodu değişti", "gruba eklendi",
            "gruptan ayrıldı", "aramayı cevaplamadı", "sesli arama"
        ]
        
        # WhatsApp dışa aktarım formatları için Regex desenleri
        # Format 1: 19.01.2024 15:30 - Kullanıcı Adı: Mesaj
        pattern1 = re.compile(r"(\d{1,2}\.\d{1,2}\.\d{2,4}) (\d{1,2}:\d{2}) - ([^:]+): (.+)")
        # Format 2: [19.01.2024 15:30:05] Kullanıcı Adı: Mesaj
        pattern2 = re.compile(r"\[(\d{1,2}\.\d{1,2}\.\d{2,4}) (\d{2}:\d{2}:\d{2})\] (.*?): (.+)")

        self.df = self._dosyayi_dataframe_yap(pattern1, pattern2)
        
        if not self.df.empty:
            # Tarih ve saat sütunlarını birleştirip datetime formatına çevirelim
            self.df['tarih_saat'] = pd.to_datetime(self.df['date'] + ' ' + self.df['time'], dayfirst=True, errors='coerce')
            # Hatalı parse edilen tarihleri (NaT) temizleyelim
            self.df.dropna(subset=['tarih_saat'], inplace=True)

    def _dosyayi_dataframe_yap(self, pattern1, pattern2):
        """Metin dosyasını okur ve bir pandas DataFrame'e dönüştürür."""
        with open(self.dosya_yolu, "r", encoding="utf-8") as f:
            lines = f.readlines()

        data = []
        for line in lines:
            match = pattern1.match(line) or pattern2.match(line)
            if match:
                date, time, sender, message = match.groups()
                # Sistem mesajlarını ve URL'leri filtrele
                if not self._sistem_mesaji_mi(message):
                    data.append({
                        "date": date,
                        "time": time,
                        "sender": sender.strip(),
                        "message": message.strip()
                    })
        
        print(f"📊 Toplam {len(data)} adet anlamlı mesaj yüklendi (sistem mesajları filtrelendi).")
        return pd.DataFrame(data)

    def _sistem_mesaji_mi(self, message):
        """Bir mesajın sistem mesajı olup olmadığını kontrol eder."""
        msg_lower = message.lower().strip()
        
        # Boş veya çok kısa mesajları atla
        if not msg_lower or len(msg_lower) < 2:
            return True
        
        # Sadece URL içeren mesajları atla
        if re.fullmatch(r"https?://\S+", msg_lower):
            return True
        
        # Önceden tanımlanmış sistem mesajı listesini kontrol et
        for sistem_mesaji in self.sistem_mesajlari:
            if sistem_mesaji in msg_lower:
                return True
        
        return False

    def _mesaji_temizle(self, msg):
        """Metni analiz için temizler: küçük harfe çevirir, noktalama ve linkleri kaldırır."""
        msg = msg.lower()
        msg = re.sub(r"http\S+|www\S+|https\S+", "", msg)  # URL'ler
        msg = re.sub(r"[^\w\s]", "", msg)  # Noktalama işaretleri
        msg = re.sub(r"\d+", "", msg) # Sayılar
        msg = re.sub(r"\s+", " ", msg).strip()  # Fazla boşluklar
        return msg

    def _kelime_sayaci(self, text, kelime_listesi=None):
        """Verilen metindeki kelimeleri sayar."""
        temiz_metin = self._mesaji_temizle(text)
        kelimeler = [kelime for kelime in temiz_metin.split() if kelime not in stop_words.liste]
        
        if kelime_listesi:
            hedef_liste = set(k.lower() for k in kelime_listesi)
            kelimeler = [k for k in kelimeler if k in hedef_liste]
            
        return Counter(kelimeler)

    def genel_bakis(self):
        """Sohbetin genel istatistiklerini döndürür."""
        if self.df.empty:
            return "Veri bulunamadı."
        
        ilk_mesaj_tarihi = self.df['tarih_saat'].min().strftime('%d %B %Y')
        son_mesaj_tarihi = self.df['tarih_saat'].max().strftime('%d %B %Y')
        toplam_gun = (self.df['tarih_saat'].max() - self.df['tarih_saat'].min()).days
        
        return {
            "Katılımcılar": self.df['sender'].unique().tolist(),
            "İlk Mesaj Tarihi": ilk_mesaj_tarihi,
            "Son Mesaj Tarihi": son_mesaj_tarihi,
            "Sohbet Süresi (gün)": toplam_gun,
            "Toplam Mesaj Sayısı": len(self.df),
            "Toplam Kelime Sayısı": len(self._mesaji_temizle(" ".join(self.df['message'])).split())
        }

    def zaman_analizi(self):
        """Sohbetin en aktif olduğu zaman dilimlerini döndürür."""
        if self.df.empty:
            return "Veri bulunamadı."
            
        return {
            "En Aktif Ay": self.df['tarih_saat'].dt.month_name().mode()[0],
            "En Aktif Gün": self.df['tarih_saat'].dt.day_name().mode()[0],
            "En Aktif Saat": self.df['tarih_saat'].dt.hour.mode()[0]
        }
        
    def kelime_analizi(self, top_n=5):
        """Sohbette en çok kullanılan kelimeleri, hakaretleri ve sevgi sözcüklerini döndürür."""
        if self.df.empty:
            return "Veri bulunamadı."
            
        tum_metin = " ".join(self.df['message'])
        
        en_cok_kullanilanlar = self._kelime_sayaci(tum_metin).most_common(top_n)
        en_cok_kullanilan_hakaretler = self._kelime_sayaci(tum_metin, hakaretler.kelimeler).most_common(top_n)
        en_cok_kullanilan_sevgi_sozleri = self._kelime_sayaci(tum_metin, sevgi_sozcukleri.kelimeler).most_common(top_n)

        return {
            f"En Popüler {top_n} Kelime": en_cok_kullanilanlar,
            f"En Popüler {top_n} Hakaret": en_cok_kullanilan_hakaretler,
            f"En Popüler {top_n} Sevgi Sözcüğü": en_cok_kullanilan_sevgi_sozleri
        }

    def kullanici_analizi(self):
        """Her bir kullanıcının istatistiklerini ayrı ayrı döndürür."""
        if self.df.empty:
            return "Veri bulunamadı."
            
        kullanici_istatistikleri = {}
        katilimcilar = self.df['sender'].unique()
        toplam_mesaj = len(self.df)

        for kullanici in katilimcilar:
            kullanici_df = self.df[self.df['sender'] == kullanici]
            kullanici_mesajlari = " ".join(kullanici_df['message'])
            
            # Emoji sayımı için ayrı bir regex
            emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF]')
            emojiler = emoji_pattern.findall(kullanici_mesajlari)
            
            en_cok_kullanilan_kelime = self._kelime_sayaci(kullanici_mesajlari).most_common(1)
            
            kullanici_istatistikleri[kullanici] = {
                "Mesaj Sayısı": len(kullanici_df),
                "Sohbet Katkısı (%)": round((len(kullanici_df) / toplam_mesaj) * 100, 2),
                "Ortalama Mesaj Uzunluğu (kelime)": round(kullanici_df['message'].apply(lambda x: len(x.split())).mean(), 2),
                "En Sevdiği Kelime": en_cok_kullanilan_kelime[0] if en_cok_kullanilan_kelime else "N/A",
                "Kullandığı Emoji Sayısı": len(emojiler),
                "En Sevdiği Emoji": Counter(emojiler).most_common(1)[0] if emojiler else "N/A"
            }
        
        return kullanici_istatistikleri


# === ANA ÇALIŞTIRMA ALANI ===
if __name__ == "__main__":
    # Pandas DataFrame'lerin konsolda daha iyi görünmesi için ayarlar
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 500)
    pd.set_option("display.expand_frame_repr", False)

    # Analiz edilecek dosyanın yolu
    sohbet_dosyasi = "wp_datas/ahsenim.txt"
    
    try:
        # Analiz nesnesini oluştur
        analiz = WhatsappAnalizi(sohbet_dosyasi)

        # Analizleri çalıştır ve sonuçları yazdır
        if not analiz.df.empty:
            print("\n" + "="*50)
            print("SOHBET GENEL BAKIŞ")
            print("="*50)
            genel_bakis = analiz.genel_bakis()
            for anahtar, deger in genel_bakis.items():
                print(f"{anahtar}: {deger}")
            
            print("\n" + "="*50)
            print("AKTİVİTE ZAMANLARI")
            print("="*50)
            zaman_analizi = analiz.zaman_analizi()
            for anahtar, deger in zaman_analizi.items():
                print(f"{anahtar}: {deger}")
            
            print("\n" + "="*50)
            print("KELİME ANALİZİ")
            print("="*50)
            kelime_analizi = analiz.kelime_analizi(top_n=5)
            for baslik, liste in kelime_analizi.items():
                print(f"-> {baslik}:")
                if liste:
                    for kelime, sayi in liste:
                        print(f"    - {kelime}: {sayi} kez")
                else:
                    print("    - (Bulunamadı)")

            print("\n" + "="*50)
            print("KULLANICI BAZLI ANALİZ")
            print("="*50)
            kullanici_analizi = analiz.kullanici_analizi()
            for kullanici, veriler in kullanici_analizi.items():
                print(f"\n--- {kullanici} ---")
                for anahtar, deger in veriler.items():
                    print(f"{anahtar}: {deger}")
        
    except FileNotFoundError:
        print(f"HATA: '{sohbet_dosyasi}' adında bir dosya bulunamadı.")
    except Exception as e:
        print(f"Beklenmedik bir hata oluştu: {e}")