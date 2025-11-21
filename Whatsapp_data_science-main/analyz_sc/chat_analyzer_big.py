import pandas as pd
import re
import sys
from collections import Counter
import warnings
import os
from io import StringIO

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
# Bu modüllerin aynı dizinde bulunduğunu varsayıyoruz:
# hakaretler.py içinde 'kelimeler' listesi olmalı (örn: kelimeler = ["kufur1", "kufur2"])
# sevgi_sozcukleri.py içinde 'kelimeler' listesi olmalı (örn: kelimeler = ["askim", "canim"])
# stop_words.py içinde 'liste' listesi olmalı (örn: liste = ["bir", "ve", "de"])
import hakaretler
import sevgi_sozcukleri
import stop_words

warnings.filterwarnings("ignore", category=UserWarning)

class WhatsappAnalizi:
    """
    WhatsApp sohbet logu analiz sınıfı.
    Bir WhatsApp sohbet dışa aktarım dosyasını (.txt) ayrıştırır ve
    mesaj kalıpları, kullanıcı etkinliği, kelime kullanımı ve daha fazlası hakkında
    çeşitli analitik bilgiler sunar.
    """
    def __init__(self, *files):
        """
        WhatsappAnalizi sınıfını sohbet dosyasıyla başlatır ve içeriğini ayrıştırır.

        Args:
            *files: Bir veya daha fazla WhatsApp sohbet dışa aktarım dosyasının yolu yerine,
                    doğrudan dosya benzeri nesneler (örn: io.StringIO nesneleri) alacak şekilde güncellendi.
        """
        sys.stdout.reconfigure(encoding="utf-8")
        # Pandas DataFrame'lerinin konsol çıktısını iyileştirmek için görüntüleme seçeneklerini ayarla
        pd.set_option("display.max.columns", None)
        pd.set_option("display.max.rows", None)
        pd.set_option("display.max_colwidth", None)
        pd.set_option("display.width", 5000)
        pd.set_option("display.expand_frame_repr", False)

        self.files = files # Dosya nesnelerini doğrudan sakla
        self.system_messages = self._sistem_mesajlarini_tanimla()
        
        # WhatsApp dışa aktarımlarındaki farklı tarih/saat formatlarını işlemek için regex desenleri
        self.pattern1 = re.compile(r"(\d{1,2}\.\d{1,2}\.\d{4}) (\d{1,2}:\d{2}) - ([^:]+): (.+)")
        self.pattern2 = re.compile(r"\[(\d{1,2}\.\d{1,2}\.\d{4}) (\d{2}:\d{2}:\d{2})\] (.*?): (.+)")

        self.df = self._tum_sohbetleri_birlestir()
        print(f"📊 Toplam {len(self.df)} gerçek mesaj yüklendi (sistem mesajları filtrelendi)")

    def _sistem_mesajlarini_tanimla(self):
        """Sık kullanılan WhatsApp sistem mesajlarının kapsamlı bir listesini tanımlar ve döndürür."""
        return [
            "<medya dahil edilmedi>", "media omitted", "görüntü dahil edilemedi", 
            "image omitted", "video dahil edilemedi", "video omitted",
            "ses dahil edilemedi", "audio omitted", "belge dahil edilemedi",
            "document omitted", "gif dahil edilemedi", "gif omitted",
            "çıkartma dahil edilemedi", "sticker omitted", "konum dahil edilemedi",
            "location omitted", "kişi dahil edilemedi", "contact omitted",
            "bu mesaj silindi", "this message was deleted", "mesaj silindi",
            "message deleted", "güvenlik kodu değişti", "security code changed",
            "şifreleme ayarları değişti", "encryption settings changed",
            "gruba eklendi", "added to the group", "gruptan ayrıldı",
            "left the group", "grup oluşturuldu", "group created",
            "grup konusu değiştirildi", "group subject changed",
            "grup resmi değiştirildi", "group icon changed",
            "grup ayarları değiştirildi", "group settings changed",
            "yönetici olarak atandı", "now an admin", "artık yönetici değil",
            "no longer an admin", "davet bağlantısı sıfırlandı",
            "invite link reset", "grubun açıklaması değiştirildi",
            "group description changed", "mesajlar uçtan uca şifrelendi",
            "messages are end-to-end encrypted", "aramayı cevaplamadı",
            "missed call", "arama", "call", "sesli arama", "voice call",
            "görüntülü arama", "video call", "çevrimiçi", "online",
            "son görülme", "last seen", "yazıyor", "typing",
            "ses kaydediyor", "recording audio"
        ]

    def _sistem_mesaji_mi(self, message):
        """
        Verilen mesaj dizesinin bir WhatsApp sistem mesajı olup olmadığını kontrol eder.

        Args:
            message (str): Kontrol edilecek mesaj içeriği.

        Returns:
            bool: Sistem mesajıysa True, aksi takdirde False.
        """
        message_lower = message.lower().strip()
        
        if not message_lower or len(message_lower) < 2:
            return True
        
        for system_msg in self.system_messages:
            if system_msg in message_lower:
                return True
        
        url_pattern = re.compile(r'^https?://\S+$')
        if url_pattern.match(message_lower):
            return True
        
        return False

    def _satiri_ayristir(self, line):
        """
        Sohbet logunun tek bir satırını tanımlanmış regex desenlerini kullanarak ayrıştırmaya çalışır.

        Args:
            line (str): Sohbet dışa aktarım dosyasından tek bir satır.

        Returns:
            tuple veya None: Başarıyla ayrıştırılırsa (tarih, saat, gönderen, mesaj) tuple'ı, aksi takdirde None.
        """
        match = self.pattern1.match(line) or self.pattern2.match(line)
        if match:
            return match.groups()
        return None

    def _sohbet_verilerini_yukle_ve_filtrele(self, file_obj):
        """
        Sohbet verilerini dosya nesnesinden yükler, her satırı ayrıştırır ve sistem mesajlarını filtreler.

        Args:
            file_obj: Okunacak dosya benzeri nesne (örn: io.StringIO).

        Returns:
            pd.DataFrame: Filtrelenmiş sohbet mesajlarını içeren bir DataFrame.
        """
        parsed_data = []

        file_obj.seek(0)  # Dosya işaretçisini başlangıca getir
        lines = file_obj.read().splitlines()

        for line in lines:
            parsed_line = self._satiri_ayristir(line)
            if parsed_line:
                date, time, sender, message = parsed_line
                if not self._sistem_mesaji_mi(message):
                    parsed_data.append({
                        "date": date,
                        "time": time,
                        "sender": sender.strip(),
                        "message": message.strip()
                    })
        return pd.DataFrame(parsed_data)
    
    def _tum_sohbetleri_birlestir(self):
        """
        Mesaj dizilerini içeren df leri birleştiren method. 
        Büyük bir analiz için kullanışlı.
        """
        big_df = []
        for file_obj in self.files:
            big_df.append(self._sohbet_verilerini_yukle_ve_filtrele(file_obj))
        return pd.concat(big_df, ignore_index=True)

    def _mesaji_temizle(self, msg):
        """
        Bir mesaj dizesi üzerinde gelişmiş temizleme yapar.
        URL'leri, bahsetmeleri (@kullanıcı), hashtag'leri (#etiket), e-posta adreslerini,
        telefon numaralarını, çoğu noktalama işaretini (emojileri koruyarak) ve sayıları kaldırır.

        Args:
            msg (str): Temizlenecek mesaj dizesi.

        Returns:
            str: Temizlenmiş mesaj dizesi.
        """
        if pd.isna(msg): # NaN mesajları ele al
            return ""
        
        msg = str(msg).lower() # Mesajın string olduğundan emin ol
        msg = re.sub(r"http\S+|www\S+|https\S+", "", msg)  # URL'ler
        msg = re.sub(r"@\w+", "", msg)  # Bahsetmeler (@kullanıcı)
        msg = re.sub(r"#\w+", "", msg)  # Hashtag'ler (#etiket)
        msg = re.sub(r"\S+@\S+\.\S+", "", msg)  # E-posta adresleri
        msg = re.sub(r"[\+]?[1-9]?[0-9]{7,15}", "", msg)  # Telefon numaraları
        
        # Özel karakterleri kaldırırken emojileri koru (unicode aralıkları)
        emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002600-\U000027BF\U0001f900-\U0001f9ff,\U0001FA70-\U0001FAFF,\U0001F3FB-\U0001F3FF]')
        
        # Emojileri geçici olarak sakla ve diğer karakterleri temizle
        emojis_found = emoji_pattern.findall(msg)
        msg_without_emojis = emoji_pattern.sub(" ", msg)
        
        # Alfanümerik olmayan karakterleri kaldır (boşluklar hariç)
        msg_cleaned_punct = re.sub(r"[^\w\s]", " ", msg_without_emojis)
        
        # Tek başına duran sayıları kaldır
        msg_cleaned_numbers = re.sub(r"\b\d+\b", "", msg_cleaned_punct)
        
        # Fazla boşlukları kaldır
        msg_cleaned_spaces = re.sub(r"\s+", " ", msg_cleaned_numbers)
        
        # Emojileri tekrar ekle (basit bir yaklaşım, orijinal konumunu mükemmel koruyamayabilir)
        # Emojilerin orijinal konumunda kalmasını isterseniz daha karmaşık bir regex gerekebilir.
        for emoji in emojis_found:
            msg_cleaned_spaces += " " + emoji 
        
        return msg_cleaned_spaces.strip()

    def _df_den_kelimeleri_al(self, df):
        """Bir DataFrame'deki mesajlardan temizlenmiş ve durak kelimeler içermeyen kelimeleri çıkarır."""
        text = " ".join(df["message"].dropna().astype(str)) # Temizlemeden önce string türü olduğundan emin ol
        cleaned = self._mesaji_temizle(text)
        words = [w for w in cleaned.split() if w not in stop_words.liste]
        return words

    def _listeden_kelime_say(self, df, word_list):
        """
        Bir DataFrame'deki mesajlar içinde belirli bir kelime listesindeki kelimelerin geçişini sayar.
        
        Args:
            df (pd.DataFrame): Mesajları içeren DataFrame.
            word_list (list): Aranacak kelimelerin listesi.

        Returns:
            pd.DataFrame: 'kelime' ve 'frekans' sütunlarını içeren DataFrame.
        """
        word_set = set(w.lower() for w in word_list)
        target_words = []
        for msg in df["message"].dropna().astype(str):
            words_in_msg = self._mesaji_temizle(msg).split()
            found = [word for word in words_in_msg if word in word_set]
            target_words.extend(found)
        
        word_counts = Counter(target_words).most_common()
        return pd.DataFrame(word_counts, columns=["kelime", "frekans"])

    def _zaman_serisi_ayristir(self, series, olcek):
        """
        Zaman tabanlı serileri (tarih veya saat) istenen ölçeklere (ay, saat, dakika) ayrıştırır.

        Args:
            series (pd.Series): Tarih veya saat dizelerini içeren Pandas Serisi.
            olcek (str): İstenen zaman ölçeği ('year', 'month', 'day', 'hour', 'minute').

        Returns:
            list: Ayrıştırılmış zaman dizelerinin listesi.
        """
        formats = {
            "year": "%Y",
            "month": "%m.%Y",
            "day": "%d.%m.%Y",
            "hour": "%H:00",
            "minute": "%M"
        }
        if olcek not in formats:
            return []
        try:
            # Tarih ayrıştırma için dayfirst=True kullan (tutarlı davranış için)
            parsed = pd.to_datetime(series, errors='coerce', dayfirst=True)
            return parsed.dt.strftime(formats[olcek]).dropna().tolist()
        except Exception as e:
            warnings.warn(f"'{olcek}' ölçeği için zaman ayrıştırma başarısız oldu: {e}", UserWarning)
            return []
    
    def _df_icin_kelime_sayisini_al(self, df):
        """Verilen DataFrame için toplam anlamlı kelime sayısını döndüren yardımcı fonksiyon."""
        return len(self._df_den_kelimeleri_al(df))

    def _listeden_bulunan_kelimeleri_al(self, df, word_list):
        """Verilen DataFrame'deki mesajlar içinde belirli bir listeden bulunan tüm kelimeleri döndüren yardımcı fonksiyon."""
        word_set = set(w.lower() for w in word_list)
        all_found_words = []
        for msg in df["message"].dropna().astype(str):
            words_in_msg = self._mesaji_temizle(msg).split()
            all_found_words.extend([word for word in words_in_msg if word in word_set])
        return all_found_words

    # --- Temel Analiz Metotları (Kullanıcıya özel ve Grup genelinde) ---

    def kullanici_ozetini_al(self, user_name):
        """
        Belirli bir kullanıcının sohbet etkinliğinin ayrıntılı bir özetini oluşturur.

        Args:
            user_name (str): Analiz edilecek kullanıcının adı.

        Returns:
            dict: Kullanıcı için çeşitli istatistikler içeren bir sözlük.
        """
        user_df = self.df[self.df["sender"] == user_name].reset_index(drop=True)
        if user_df.empty:
            return {"kullanici": user_name, "hata": "Kullanıcı bulunamadı veya filtrelemeden sonra mesaj yok."}

        toplam_mesaj_sayisi = len(user_df)
        toplam_kelime_sayisi = self._df_icin_kelime_sayisini_al(user_df)
        
        # Zaman tabanlı etkinlik
        yillara_gore_sohbet = self._zaman_serisi_ayristir(user_df["date"], "year")
        en_aktif_yil = Counter(yillara_gore_sohbet).most_common(1)
        aylara_gore_sohbet = self._zaman_serisi_ayristir(user_df["date"], "month")
        en_aktif_ay = Counter(aylara_gore_sohbet).most_common(1)
        gunlere_gore_sohbet = self._zaman_serisi_ayristir(user_df["date"], "day")
        en_aktif_gun = Counter(gunlere_gore_sohbet).most_common(1)
        saatlere_gore_sohbet = self._zaman_serisi_ayristir(user_df["time"], "hour")
        en_aktif_saat = Counter(saatlere_gore_sohbet).most_common(1)
        dakikalara_gore_sohbet = self._zaman_serisi_ayristir(user_df["time"], "minute")
        en_aktif_dakika = Counter(dakikalara_gore_sohbet).most_common(1)
        
        # Kelime analizi
        tum_kelimeler = self._df_den_kelimeleri_al(user_df)
        en_cok_kullanilan_kelimeler = Counter(tum_kelimeler).most_common(3) # En çok kullanılan ilk 3 genel kel
        
        en_cok_hakaret_df = self._listeden_kelime_say(user_df, hakaretler.kelimeler)
        en_cok_sevgi_sozcugu_df = self._listeden_kelime_say(user_df, sevgi_sozcukleri.kelimeler)

        en_cok_hakaret_top3 = en_cok_hakaret_df.head(3).to_records(index=False).tolist() if not en_cok_hakaret_df.empty else []
        en_cok_sevgi_sozcugu_top3 = en_cok_sevgi_sozcugu_df.head(3).to_records(index=False).tolist() if not en_cok_sevgi_sozcugu_df.empty else []

        return {
            "kullanici": user_name,
            "toplam_mesaj_sayisi": toplam_mesaj_sayisi,
            "toplam_kelime_sayisi": toplam_kelime_sayisi,
            "en_cok_kullanilan_kelime": en_cok_kullanilan_kelimeler[0] if en_cok_kullanilan_kelimeler else (None, 0),
            "ilk_3_en_cok_kullanilan_kelime": en_cok_kullanilan_kelimeler,
            "ilk_3_hakaret": en_cok_hakaret_top3,
            "ilk_3_sevgi_sozcugu": en_cok_sevgi_sozcugu_top3,
            "en_aktif_yil": en_aktif_yil[0] if en_aktif_yil else (None, None),
            "en_aktif_ay": en_aktif_ay[0] if en_aktif_ay else (None, None),
            "en_aktif_gun": en_aktif_gun[0] if en_aktif_gun else (None, None),
            "en_aktif_saat": en_aktif_saat[0] if en_aktif_saat else (None, None),
            "en_aktif_dakika": en_aktif_dakika[0] if en_aktif_dakika else (None, None),
            "ortalama_mesaj_uzunlugu_karakter": user_df['message'].astype(str).str.len().mean()
        }
    
    def tum_kullanici_ozetlerini_al(self):
        """
        Sohbetteki tüm benzersiz kullanıcılar için bir özet oluşturur.

        Returns:
            list[dict]: Her biri bir kullanıcının özetini içeren sözlüklerin listesi.
        """
        tum_ozetler = []
        for user in self.df["sender"].unique():
            tum_ozetler.append(self.kullanici_ozetini_al(user))
        return tum_ozetler

    def grup_en_cok_kullanilan_kelimeler(self, n=5):
        """
        Tüm grup sohbetinde en çok kullanılan ilk 'n' kelimeyi döndürür.

        Args:
            n (int): Döndürülecek en çok kullanılan kelime sayısı. Varsayılan: 5.

        Returns:
            list: (kelime, sayı) tuple'larının listesi.
        """
        tum_kelimeler = self._df_den_kelimeleri_al(self.df)
        return Counter(tum_kelimeler).most_common(n)

    def grup_en_cok_hakaretler(self, n=3):
        """
        Tüm grup sohbetinde en çok kullanılan ilk 'n' hakareti döndürür.

        Args:
            n (int): Döndürülecek en çok kullanılan hakaret sayısı. Varsayılan: 3.

        Returns:
            list: (kelime, sayı) tuple'larının listesi.
        """
        return self._listeden_kelime_say(self.df, hakaretler.kelimeler).head(n).to_records(index=False).tolist()

    def grup_en_cok_sevgi_sozcukleri(self, n=3):
        """
        Tüm grup sohbetinde en çok kullanılan ilk 'n' sevgi sözcüğünü döndürür.

        Args:
            n (int): Döndürülecek en çok kullanılan sevgi sözcüğü sayısı. Varsayılan: 3.

        Returns:
            list: (kelime, sayı) tuple'larının listesi.
        """
        return self._listeden_kelime_say(self.df, sevgi_sozcukleri.kelimeler).head(n).to_records(index=False).tolist()

    def sohbet_genel_bilgileri(self):
        """
        Tüm sohbet hakkında genel bilgiler sağlar.

        Returns:
            dict: Genel sohbet istatistiklerini içeren bir sözlük.
        """
        dates = pd.to_datetime(self.df['date'], dayfirst=True, errors='coerce')
        total_messages = len(self.df)
        total_words = self._df_icin_kelime_sayisini_al(self.df)
        
        return {
            'toplam_mesaj_sayisi': total_messages,
            'toplam_katilimci_sayisi': len(self.df['sender'].unique()),
            'katilimcilarin_listesi': sorted(self.df['sender'].unique().tolist()),
            'baslangic_tarihi': dates.min().strftime('%Y-%m-%d') if not dates.empty else None,
            'bitis_tarihi': dates.max().strftime('%Y-%m-%d') if not dates.empty else None,
            'sure_gun_olarak': (dates.max() - dates.min()).days if not dates.empty else 0,
            'gunluk_ortalama_mesaj': total_messages / max((dates.max() - dates.min()).days, 1) if not dates.empty else 0,
            'en_aktif_ay': dates.dt.to_period('M').mode().values[0].strftime('%Y-%m') if not dates.empty else None,
            'sohbet_teki_toplam_kelime_sayisi': total_words,
            'mesaj_basi_ortalama_kelime': total_words / max(total_messages, 1),
            'ortalama_mesaj_uzunlugu_karakter': self.df['message'].astype(str).str.len().mean()
        }

    def mesaj_istatistiklerini_al(self):
        """
        Mesajların kendileri hakkında çeşitli istatistiksel metrikler (uzunluk, noktalama, büyük harf kullanımı) döndürür.

        Returns:
            dict: Mesaj düzeyinde istatistikleri içeren bir sözlük.
        """
        messages = self.df['message'].astype(str).dropna() # Mesajların string olduğundan emin ol
        
        return {
            'toplam_mesaj_sayisi': len(messages),
            'ortalama_mesaj_uzunlugu_karakter': messages.str.len().mean(),
            'en_uzun_mesaj_karakter': messages.str.len().max(),
            'en_kisa_mesaj_karakter': messages.str.len().min(),
            'sohbet_teki_toplam_karakter_sayisi': messages.str.len().sum(),
            'soru_isareti_iceren_mesajlar': messages.str.contains(r'\?', na=False).sum(),
            'unlem_isareti_iceren_mesajlar': messages.str.contains(r'!', na=False).sum(),
            'tamami_buyuk_harfli_mesajlar': messages[messages.str.len() > 3].apply(lambda x: x.isupper()).sum() # Kısa mesajları filtrele (yanlış pozitifleri önlemek için)
        }

    def emoji_analizini_al(self):
        """
        Sohbetteki emoji kullanımı hakkında analiz yapar.

        Returns:
            dict: Emoji ile ilgili istatistikleri içeren bir sözlük.
        """
        emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002600-\U000027BF\U0001f900-\U0001f9ff\U0001f600-\U0001f64f]')
        
        tum_emojiler = []
        emoji_iceren_mesaj_sayisi = 0
        for msg in self.df['message'].dropna().astype(str):
            emojiler = emoji_pattern.findall(msg)
            if emojiler:
                tum_emojiler.extend(emojiler)
                emoji_iceren_mesaj_sayisi += 1
        
        emoji_sayilari = Counter(tum_emojiler)
        return {
            'toplam_kullanilan_emoji': len(tum_emojiler),
            'benzersiz_kullanilan_emoji': len(emoji_sayilari),
            'en_cok_kullanilan_10_emoji': emoji_sayilari.most_common(10),
            'emoji_iceren_mesaj_sayisi': emoji_iceren_mesaj_sayisi,
            'emoji_iceren_mesajlarin_yuzdesi': (emoji_iceren_mesaj_sayisi / len(self.df)) * 100 if len(self.df) > 0 else 0
        }

    def en_aktif_gunleri_al(self, n=5):
        """
        Sohbetteki en aktif 'n' günü mesaj sayısına göre belirler ve döndürür.

        Args:
            n (int): Döndürülecek en aktif gün sayısı. Varsayılan: 5.

        Returns:
            dict: Anahtarların tarihler (YYYY-MM-DD), değerlerin ise mesaj sayıları olduğu bir sözlük.
        """
        # 'full_date' sütununun mevcut ve datetime türünde olduğundan emin ol
        self.df['full_date'] = pd.to_datetime(self.df['date'], dayfirst=True, errors='coerce')
        # Tarih ayrıştırma hatası olan satırları düşür
        df_gecerli_tarihler = self.df.dropna(subset=['full_date'])
        
        if df_gecerli_tarihler.empty:
            return {}

        gunluk_sayimlar = df_gecerli_tarihler.groupby(df_gecerli_tarihler['full_date'].dt.date).size()
        # Anahtarlardaki tarih nesnelerini string'e dönüştür (kolay okunabilirlik için)
        return {str(date): count for date, count in gunluk_sayimlar.nlargest(n).items()}

    def kullanici_karsilastirma_metrikleri(self):
        """
        Çeşitli sohbet metriklerine göre kullanıcıların karşılaştırmalı analizini sağlar.

        Returns:
            dict: Anahtarların kullanıcı adları, değerlerin ise karşılaştırmalı metriklerini içeren
                  sözlükler olduğu bir sözlük.
        """
        karsilastirma = {}
        emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002600-\U000027BF\U0001f900-\U0001f9ff\U0001f600-\U0001f64f]')

        toplam_sohbet_mesaji = len(self.df)
        
        for user in self.df['sender'].unique():
            user_df = self.df[self.df['sender'] == user]
            user_messages = user_df['message'].astype(str).dropna()

            user_emojiler = []
            for msg in user_messages:
                emojiler = emoji_pattern.findall(msg)
                user_emojiler.extend(emojiler)
            
            user_mesaj_sayisi = len(user_messages)
            user_kelime_sayisi = self._df_icin_kelime_sayisini_al(user_df)

            karsilastirma[user] = {
                'mesaj_sayisi': user_mesaj_sayisi,
                'toplam_aktivite_yuzdesi': (user_mesaj_sayisi / toplam_sohbet_mesaji) * 100 if toplam_sohbet_mesaji > 0 else 0,
                'ortalama_mesaj_uzunlugu_karakter': user_messages.str.len().mean(),
                'toplam_kelime_sayisi': user_kelime_sayisi,
                'soru_iceren_mesajlar': user_messages.str.contains(r'\?', na=False).sum(),
                'unlem_iceren_mesajlar': user_messages.str.contains(r'!', na=False).sum(),
                'gonderilen_toplam_emoji': len(user_emojiler),
                'tamami_buyuk_harfli_mesaj_sayisi': user_messages[user_messages.str.len() > 5].apply(lambda x: x.isupper()).sum()
            }
        
        # Kullanıcıları mesaj sayısına göre sırala (daha iyi karşılaştırma görünümü için)
        siralikarsilastirma = dict(sorted(karsilastirma.items(), key=lambda item: item[1]['mesaj_sayisi'], reverse=True))
        return siralikarsilastirma

    def ruh_sagligi_analizi(self):
        """
        Saldırgan ve sevgi sözcüğü kullanımına dayalı temel bir 'ruh sağlığı' ve duygu analizi yapar.
        **NOT: Bu, çok basitleştirilmiş bir gösterimdir ve gerçek ruh sağlığı değerlendirmesi için KULLANILMAMALIDIR.**

        Returns:
            dict: Duyguyla ilgili kelime sayılarını ve basit bir risk puanını içeren bir sözlük.
        """
        kullanilan_hakaretler = Counter(self._listeden_bulunan_kelimeleri_al(self.df, hakaretler.kelimeler))
        kullanilan_sevgi_sozcukleri = Counter(self._listeden_bulunan_kelimeleri_al(self.df, sevgi_sozcukleri.kelimeler))

        hakaret_sayisi = sum(kullanilan_hakaretler.values())
        sevgi_sayisi = sum(kullanilan_sevgi_sozcukleri.values())
        toplam_mesaj = len(self.df)

        # Basit risk puanı hesaplaması (kavramsal, klinik olarak geçerli değil)
        risk_puani = 0
        if hakaret_sayisi > sevgi_sayisi * 2: # Hakaretler sevgi sözcüklerinden belirgin şekilde fazlaysa
            risk_puani += 20
        elif hakaret_sayisi > sevgi_sayisi:
            risk_puani += 10
        
        if sevgi_sayisi == 0 and toplam_mesaj > 0: # Hiç sevgi sözcüğü yoksa
            risk_puani += 15

        return {
            'toplam_hakaret_kelime_sayisi': hakaret_sayisi,
            'toplam_sevgi_kelime_sayisi': sevgi_sayisi,
            'hakaret_sevgi_orani': hakaret_sayisi / max(sevgi_sayisi, 1),
            'basit_risk_puani': risk_puani, # Yüksek puan, kelime kullanımına göre daha olumsuz duygu/risk gösterir
            'analizdeki_en_cok_hakaretler': kullanilan_hakaretler.most_common(5),
            'analizdeki_en_cok_sevgi_sozcukleri': kullanilan_sevgi_sozcukleri.most_common(5)
        }
    

# === Ana Çalıştırma Alanı (Demonstrasyon) ===
# Örnek kullanım için StringIO kullanarak dosya içeriğini simüle ediyoruz.
# Gerçek bir web uygulamasında, kullanıcıdan gelen dosya yüklemesini
# doğrudan bir dosya nesnesi olarak alacaksınız (örn. Flask'ta request.files['file'].stream)

# Dosya içeriklerini manuel olarak yüklüyoruz veya bir örnek oluşturuyoruz
# Gerçek kullanımda bu satırları değiştireceksiniz.
# Varsayımsal sohbet içeriği
sample_chat_content1 = """
01.01.2023 10:00 - Ahsen: Merhaba, nasılsın?
01.01.2023 10:01 - Burak: İyiyim, sen?
01.01.2023 10:02 - Ahsen: Ben de iyiyim. Bugün hava çok güzel! 😊
01.01.2023 10:03 - Burak: Evet, harika. Toplantı nasıl geçti?
01.01.2023 10:04 - Ahsen: İyiydi, teşekkürler. Biraz yoruldum sadece.
01.01.2023 10:05 - Burak: Anladım. Akşama ne yapıyorsun?
01.01.2023 10:06 - Ahsen: Bilgisayar başında biraz çalışacağım, sonra belki kitap okurum.
01.01.2023 10:07 - Burak: Süper. Ben de biraz kod yazacağım.
01.01.2023 10:08 - Ahsen: Kolay gelsin.
01.01.2023 10:09 - Burak: Sana da.
01.01.2023 10:10 - Ahsen: Teşekkürler canım!
01.01.2023 10:11 - Burak: Rica ederim tatlım.
"""

sample_chat_content2 = """
02.01.2023 11:00 - Burak: Selam Ahsen, dün geceki film harikaydı.
02.01.2023 11:01 - Ahsen: Katılıyorum! Özellikle sonu çok şaşırtıcıydı.
02.01.2023 11:02 - Burak: Kesinlikle. Ne kadar saçma bir durumdu o öyle! 🤬
02.01.2023 11:03 - Ahsen: Evet, biraz gergindi. Ama yine de çok sevdim. ❤️
02.01.2023 11:04 - Burak: Ben de. Yarın için planın var mı?
02.01.2023 11:05 - Ahsen: Henüz yok. Neden?
02.01.2023 11:06 - Burak: Kahve içmeye ne dersin?
02.01.2023 11:07 - Ahsen: Harika fikir! Saat kaç gibi?
02.01.2023 11:08 - Burak: Öğleden sonra. sana haber veririm.
02.01.2023 11:09 - Ahsen: Tamamdır! Görüşürüz. 🥰
02.01.2023 11:10 - Burak: Görüşürüz.
"""


if __name__ == "__main__":
    # StringIO nesnelerini kullanarak dosya içeriğini simüle ediyoruz
    # Gerçek uygulamada, bu nesneler doğrudan kullanıcıdan yüklenebilir.
    file_obj1 = StringIO(sample_chat_content1)
    file_obj2 = StringIO(sample_chat_content2)

    # WhatsappAnalizi sınıfını doğrudan dosya nesneleri ile başlat
    analiz_obj = WhatsappAnalizi(file_obj1, file_obj2)
    
    print("\n" + "="*50)
    print("           WHATSAPP SOHBET ANALİZİ")
    print("="*50)

    # --- 1. Genel Sohbet Bilgileri ---
    print("\n### Genel Sohbet Özet Bilgileri ###")
    sohbet_bilgileri = analiz_obj.sohbet_genel_bilgileri()
    for key, value in sohbet_bilgileri.items():
        print(f"  **{key.replace('_', ' ').capitalize()}**: {value}")
    
    # --- 2. Mesaj İstatistikleri ---
    print("\n### Mesaj Kullanım İstatistikleri ###")
    mesaj_istatistikleri = analiz_obj.mesaj_istatistiklerini_al()
    for key, value in mesaj_istatistikleri.items():
        if isinstance(value, float):
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value:.2f}")
        else:
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value}")

    # --- 3. Emoji Analizi ---
    print("\n### Emoji Kullanım Analizi ###")
    emoji_analizi = analiz_obj.emoji_analizini_al()
    for key, value in emoji_analizi.items():
        if isinstance(value, float):
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value:.2f}%")
        else:
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value}")
    
    # --- 4. En Aktif Günler ---
    print("\n### En Aktif Günler (İlk 5) ###")
    en_aktif_gunler = analiz_obj.en_aktif_gunleri_al(n=5)
    if en_aktif_gunler:
        for gun, sayi in en_aktif_gunler.items():
            print(f"  **Tarih**: {gun}, **Mesaj Sayısı**: {sayi}")
    else:
        print("  En aktif günler bulunamadı.")

    # --- 5. Grup Geneli En Çok Kullanılan Kelimeler ---
    print("\n### Grup Geneli En Çok Kullanılan Kelimeler (İlk 5) ###")
    grup_top_kelimeler = analiz_obj.grup_en_cok_kullanilan_kelimeler(n=5)
    if grup_top_kelimeler:
        for kelime, sayi in grup_top_kelimeler:
            print(f"  **Kelime**: '{kelime}', **Frekans**: {sayi}")
    else:
        print("  En çok kullanılan kelimeler bulunamadı.")

    # --- 6. Grup Geneli En Çok Kullanılan Hakaretler ---
    print("\n### Grup Geneli En Çok Kullanılan Hakaretler (İlk 3) ###")
    grup_top_hakaretler = analiz_obj.grup_en_cok_hakaretler(n=3)
    if grup_top_hakaretler:
        for kelime, sayi in grup_top_hakaretler:
            print(f"  **Hakaret**: '{kelime}', **Frekans**: {sayi}")
    else:
        print("  Belirlenen hakaret kelimeleri bulunamadı.")

    # --- 7. Grup Geneli En Çok Kullanılan Sevgi Sözcükleri ---
    print("\n### Grup Geneli En Çok Kullanılan Sevgi Sözcükleri (İlk 3) ###")
    grup_top_sevgi = analiz_obj.grup_en_cok_sevgi_sozcukleri(n=3)
    if grup_top_sevgi:
        for kelime, sayi in grup_top_sevgi:
            print(f"  **Sevgi Sözcüğü**: '{kelime}', **Frekans**: {sayi}")
    else:
        print("  Belirlenen sevgi sözcükleri bulunamadı.")

    # --- 8. Kullanıcı Karşılaştırmalı Analiz ---
    print("\n### Kullanıcı Karşılaştırmalı Analiz ###")
    kullanici_karsilastirma = analiz_obj.kullanici_karsilastirma_metrikleri()
    if kullanici_karsilastirma:
        for user, metrics in kullanici_karsilastirma.items():
            print(f"\n**Kullanıcı: {user}**")
            for key, value in metrics.items():
                if isinstance(value, float):
                    print(f"  **{key.replace('_', ' ').capitalize()}**: {value:.2f}")
                else:
                    print(f"  **{key.replace('_', ' ').capitalize()}**: {value}")
    else:
        print("  Kullanıcı karşılaştırma verisi bulunamadı.")

    # --- 9. Her Kullanıcı İçin Ayrıntılı Özet ---
    print("\n### Her Kullanıcı İçin Ayrıntılı Özet ###")
    tum_kullanici_ozetleri = analiz_obj.tum_kullanici_ozetlerini_al()
    if tum_kullanici_ozetleri:
        for summary in tum_kullanici_ozetleri:
            print(f"\n**Kullanıcı: {summary['kullanici']}**")
            print(f"  **Toplam Mesaj**: {summary['toplam_mesaj_sayisi']}")
            print(f"  **Toplam Kelime**: {summary['toplam_kelime_sayisi']}")
            print(f"  **En Sık Kullanılan Kelime**: {summary['en_cok_kullanilan_kelime'][0]} ({summary['en_cok_kullanilan_kelime'][1]} kez)")
            print(f"  **En Sık Kullanılan 3 Kelime**: {summary['ilk_3_en_cok_kullanilan_kelime']}")
            print(f"  **En Sık Kullanılan 3 Hakaret**: {summary['ilk_3_hakaret']}")
            print(f"  **En Sık Kullanılan 3 Sevgi Sözcüğü**: {summary['ilk_3_sevgi_sozcugu']}")
            print(f"  **En Aktif Yıl**: {summary['en_aktif_yil']}")
            print(f"  **En Aktif Ay**: {summary['en_aktif_ay']}")
            print(f"  **En Aktif Gün**: {summary['en_aktif_gun']}")
            print(f"  **En Aktif Saat**: {summary['en_aktif_saat']}")
            print(f"  **En Aktif Dakika**: {summary['en_aktif_dakika']}")
            print(f"  **Ortalama Mesaj Uzunluğu (Karakter)**: {summary['ortalama_mesaj_uzunlugu_karakter']:.2f}")
    else:
        print("  Kullanıcı özetleri bulunamadı.")

    # --- 10. Basit Duygu ve Sözcük Analizi (Ruh Sağlığı Proxy) ---
    print("\n### Basit Duygu ve Sözcük Analizi (Ruh Sağlığı Proxy) ###")
    duygu_analizi_raporu = analiz_obj.ruh_sagligi_analizi()
    for key, value in duygu_analizi_raporu.items():
        if isinstance(value, float):
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value:.2f}")
        else:
            print(f"  **{key.replace('_', ' ').capitalize()}**: {value}")
    print("\n**UYARI: Bu 'duygu ve sözcük analizi' yalnızca kullanılan belirli kelimelere dayanır ve gerçek bir ruh sağlığı değerlendirmesi DEĞİLDİR.**")
    
    print("\n" + "="*50)
    print("              ANALİZ TAMAMLANDI")
    print("="*50)