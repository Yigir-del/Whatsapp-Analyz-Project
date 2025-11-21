import streamlit as st
import pandas as pd
import re
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO
from collections import Counter
import warnings
import sys
import os

# ⚠️ PYTHON PATH AYARLAMASI ⚠️
# Bu adım, Streamlit uygulaması alt klasörde olduğu için üst klasördeki modüllere erişimi sağlar.
# 'ŞAHSİ_PROJE' kök dizininden 'streamlit run web_sites/streamlit_app.py' komutuyla çalıştırılmalıdır.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    # Proje yapınıza göre import işlemleri
    # WhatsappAnalizi sınıfının 'chat_analyzer_big.py' içinde olduğunu varsayıyoruz.
    from analyz_sc.chat_analyzer_big import WhatsappAnalizi

    # 2. Yardımcı Modülleri Import Etme

    # Bu modüller de ana klasör seviyesinde

    from analyz_sc.hakaretler import kelimeler as hakaretler

    from analyz_sc.sevgi_sozcukleri import kelimeler as sevgi_sozcukleri

    from analyz_sc.stop_words import liste as stop_words

except ImportError as e:
    st.error(f"Modül Yükleme Hatası: Proje yapınızda (`Whatsapp_data_science` klasörü) gerekli analiz dosyaları yüklenemedi. Lütfen dosya isimlerini ve import yollarını kontrol edin. Hata: {e}")
    st.stop()


warnings.filterwarnings("ignore", category=UserWarning)

# --- Streamlit Uygulama Fonksiyonları ---

def generate_analysis(uploaded_files):
    """Yüklenen dosyaları işler ve WhatsappAnalizi örneği döndürür."""
    if not uploaded_files:
        return None, "Lütfen sohbet dosyalarını yükleyin."

    try:
        file_streams = []
        for file in uploaded_files:
            # Dosya içeriğini StringIO nesnesine okuma
            # Streamlit'in UploadedFile'ını StringIO'ya dönüştürüyoruz.
            content = file.getvalue()
            if isinstance(content, (bytes, bytearray)):
                stringio = StringIO(content.decode("utf-8", errors="replace"))
            else:
                stringio = StringIO(str(content))
            file_streams.append(stringio)

        # WhatsappAnalizi Sınıfı çağrılıyor
        analiz_obj = WhatsappAnalizi(*file_streams)
        
        if analiz_obj.df.empty:
            return None, "Yüklenen dosyalarda geçerli bir mesaj bulunamadı veya ayrıştırma başarısız oldu."
        
        return analiz_obj, None

    except Exception as e:
        # Hata ayıklama için daha detaylı hata mesajı
        st.error(f"Analiz sınıfı çağrılırken veya veri işlenirken bir hata oluştu. Hata: {e}")
        return None, "İşleme Hatası"

def main():
    st.set_page_config(
        page_title="WhatsApp Sohbet Analizi",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("💬 WhatsApp Sohbet Analiz Panosu")
    st.markdown("`.txt` formatındaki WhatsApp sohbet dışa aktarım dosyalarınızı yükleyin.")

    with st.sidebar:
        st.header("Dosyaları Yükle")
        uploaded_files = st.file_uploader(
            "Sohbet Dosyası Seç (Birden Fazla Seçilebilir)",
            type=['txt'],
            accept_multiple_files=True
        )
        st.markdown("---")
        st.info("ℹ️ Analiz modülleri üst dizindeki 'Whatsapp_data_science' klasöründen içe aktarılmıştır.")

    # Analiz başlatma
    analiz_obj, error_message = None, "Lütfen sohbet dosyalarını yükleyin."
    
    if uploaded_files:
        # generate_analysis gerçek UploadedFile nesnelerini bekler
        analiz_obj, error_message = generate_analysis(uploaded_files)


    if analiz_obj is None:
        st.warning(error_message)
        st.stop()
    

    # --- Genel Bakış Kartları ---
    st.header("📊 Genel Sohbet İstatistikleri")
    genel_bilgiler = analiz_obj.sohbet_genel_bilgileri()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    col1.metric("Toplam Mesaj", genel_bilgiler.get('toplam_mesaj_sayisi', 0))
    col2.metric("Toplam Katılımcı", genel_bilgiler.get('toplam_katilimci_sayisi', 0))
    col3.metric("Günlük Ort. Mesaj", f"{genel_bilgiler.get('gunluk_ortalama_mesaj', 0):.2f}")
    col4.metric("Ort. Kelime/Mesaj", f"{genel_bilgiler.get('mesaj_basi_ortalama_kelime', 0):.2f}")
    col5.metric("Sohbet Süresi (Gün)", genel_bilgiler.get('sure_gun_olarak', 0))

    # --- Sekmelerle Ayrıntılı Analiz ---
    tab1, tab2, tab3 = st.tabs(["👥 Kullanıcı Karşılaştırması", "📈 Zaman Serisi Analizi", "🗣️ Kelime ve Duygu Analizi"])
    
    with tab1:
        st.subheader("Katılımcıların Aktivite Metrikleri")
        
        karsilastirma_verisi = analiz_obj.kullanici_karsilastirma_metrikleri()

        # Dönüş Tipi Kontrolü ve DataFrame'e Dönüştürme
        if isinstance(karsilastirma_verisi, pd.DataFrame):
            df_karsilastirma = karsilastirma_verisi
        elif isinstance(karsilastirma_verisi, dict):
            # {kullanici: {metric: value, ...}, ...} -> DataFrame
            df_karsilastirma = pd.DataFrame.from_dict(karsilastirma_verisi, orient='index').reset_index().rename(columns={'index': 'Kullanıcı'})
        elif isinstance(karsilastirma_verisi, list) and all(isinstance(item, dict) for item in karsilastirma_verisi):
            df_karsilastirma = pd.DataFrame(karsilastirma_verisi)
        else:
            st.error("Kullanıcı Karşılaştırma verisi beklenen formatta değil. Lütfen analiz metodunuzu kontrol edin.")
            st.stop()
        
        # Boş DataFrame kontrolü
        if df_karsilastirma.empty:
            st.warning("Karşılaştırma için geçerli kullanıcı verisi bulunamadı.")
            st.stop()
            
        # Kolon isimlerini analiz sınıfındaki anahtar isimlerden Türkçe başlıklara eşleştiriyoruz
        rename_map = {}
        if 'mesaj_sayisi' in df_karsilastirma.columns:
            rename_map['mesaj_sayisi'] = 'Mesaj Sayısı'
        if 'toplam_aktivite_yuzdesi' in df_karsilastirma.columns:
            rename_map['toplam_aktivite_yuzdesi'] = 'Toplam Aktivite Yüzdesi'
        if 'ortalama_mesaj_uzunlugu_karakter' in df_karsilastirma.columns:
            rename_map['ortalama_mesaj_uzunlugu_karakter'] = 'Ort. Mesaj Uzunluğu (Karakter)'
        if 'toplam_kelime_sayisi' in df_karsilastirma.columns:
            rename_map['toplam_kelime_sayisi'] = 'Toplam Kelime Sayısı'
        if 'gonderilen_toplam_emoji' in df_karsilastirma.columns:
            rename_map['gonderilen_toplam_emoji'] = 'Gönderilen Toplam Emoji'

        if rename_map:
            df_karsilastirma.rename(columns=rename_map, inplace=True)

        # Eksik beklenen sütunları doldur (grafiklerin hata vermemesi için)
        for col in ['Mesaj Sayısı', 'Toplam Kelime Sayısı', 'Toplam Aktivite Yüzdesi', 'Gönderilen Toplam Emoji']:
            if col not in df_karsilastirma.columns:
                df_karsilastirma[col] = 0

        st.dataframe(df_karsilastirma, use_container_width=True)
        
        # Grafik: Mesaj Sayısı vs Kelime Sayısı
        fig_msg_word = px.bar(
            df_karsilastirma.melt(id_vars='Kullanıcı', 
                                  value_vars=['Mesaj Sayısı', 'Toplam Kelime Sayısı'], 
                                  var_name='Metrik', 
                                  value_name='Sayı'),
            x='Kullanıcı',
            y='Sayı',
            color='Metrik',
            barmode='group',
            title='Kullanıcıya Göre Mesaj ve Kelime Sayısı',
            height=400
        )
        st.plotly_chart(fig_msg_word, use_container_width=True)
        
        # Pasta Grafik: Toplam Aktivite Yüzdesi
        fig_pie = px.pie(
            df_karsilastirma, 
            values='Toplam Aktivite Yüzdesi', 
            names='Kullanıcı', 
            title='Toplam Sohbet Aktivitesindeki Payları',
            hole=.3
        )
        st.plotly_chart(fig_pie, use_container_width=True)

        # --- Kişiye Özel Analiz (Seçilebilir) ---
        st.markdown("---")
        st.subheader("Kişiye Özel Analiz")
        users = sorted(analiz_obj.df['sender'].dropna().unique().tolist())
        if users:
            selected_user = st.selectbox("Kullanıcı seçin:", users)
            if selected_user:
                user_summary = analiz_obj.kullanici_ozetini_al(selected_user)

                # Temel metrikler
                ucol1, ucol2, ucol3, ucol4 = st.columns(4)
                ucol1.metric("Toplam Mesaj", user_summary.get('toplam_mesaj_sayisi', 0))
                ucol2.metric("Toplam Kelime (anlamlı)", user_summary.get('toplam_kelime_sayisi', 0))
                avg_len = user_summary.get('ortalama_mesaj_uzunlugu_karakter', 0)
                ucol3.metric("Ort. Mesaj Uzunluğu (kar.)", f"{avg_len:.1f}" if avg_len else 0)
                ucol4.metric("En Aktif Saat", user_summary.get('en_aktif_saat', (None, None))[0] or "-")

                # Top 3 genel kelime
                top_words = user_summary.get('ilk_3_en_cok_kullanilan_kelime', [])
                if top_words:
                    df_top_words = pd.DataFrame(top_words, columns=['Kelime', 'Frekans'])
                    fig_user_words = px.bar(df_top_words, x='Kelime', y='Frekans', title=f"{selected_user} - En Çok Kullanılan Kelimeler")
                    st.plotly_chart(fig_user_words, use_container_width=True)
                else:
                    st.info("Bu kullanıcı için en çok kullanılan kelime verisi bulunamadı.")

                # Top hakaretler
                top_hakaret = user_summary.get('ilk_3_hakaret', [])
                if top_hakaret:
                    df_hak = pd.DataFrame(top_hakaret, columns=['Kelime', 'Frekans'])
                    fig_user_hak = px.bar(df_hak, x='Kelime', y='Frekans', title=f"{selected_user} - En Çok Kullanılan Hakaretler", color_discrete_sequence=px.colors.qualitative.Dark24)
                    st.plotly_chart(fig_user_hak, use_container_width=True)
                else:
                    st.info("Bu kullanıcı için hakaret verisi bulunamadı.")

                # Top sevgi sözcükleri
                top_sevgi = user_summary.get('ilk_3_sevgi_sozcugu', [])
                if top_sevgi:
                    df_sev = pd.DataFrame(top_sevgi, columns=['Kelime', 'Frekans'])
                    fig_user_sev = px.bar(df_sev, x='Kelime', y='Frekans', title=f"{selected_user} - En Çok Kullanılan Sevgi Sözcükleri", color_discrete_sequence=px.colors.qualitative.Pastel)
                    st.plotly_chart(fig_user_sev, use_container_width=True)
                else:
                    st.info("Bu kullanıcı için sevgi sözcüğü verisi bulunamadı.")

                # Kullanıcının emoji kullanımını göster (basit)
                try:
                    emojis = []
                    emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002600-\U000027BF\U0001f900-\U0001f9ff]')
                    user_msgs = analiz_obj.df[analiz_obj.df['sender'] == selected_user]['message'].dropna().astype(str)
                    for m in user_msgs:
                        emojis.extend(emoji_pattern.findall(m))
                    if emojis:
                        df_user_emoji = pd.DataFrame(Counter(emojis).most_common(10), columns=['Emoji', 'Sayı'])
                        fig_user_emoji = px.pie(df_user_emoji, values='Sayı', names='Emoji', title=f"{selected_user} - En Çok Kullanılan Emojiler")
                        st.plotly_chart(fig_user_emoji, use_container_width=True)
                    else:
                        st.info("Bu kullanıcı için emoji kullanımı bulunamadı.")
                except Exception:
                    # Emoji regex bazı python sürümlerinde sorun çıkarabilir; bu durumda atla
                    pass

                # --- Favori Kelimeler: Kullanıcının en çok kullandığı kelimelerden favori seçtirme ---
                fav_key = f"favorites_{selected_user}"
                # Varsayılan favoriler oturumda yoksa oluştur
                if fav_key not in st.session_state:
                    st.session_state[fav_key] = []

                choices = []
                if top_words:
                    try:
                        choices = [w for w in pd.DataFrame(top_words, columns=['Kelime', 'Frekans'])['Kelime'].tolist()]
                    except Exception:
                        choices = [w[0] if isinstance(w, (list, tuple)) and w else str(w) for w in top_words]

                if choices:
                    st.write("**Favori Kelimeler (Kullanıcı bazlı)**")
                    selected_favs = st.multiselect("Favori kelimeleri seçin (veya mevcut seçimleri güncelleyin):", choices, default=st.session_state[fav_key])
                    col_save, col_clear = st.columns([1,1])
                    if col_save.button("Kaydet", key=f"save_{selected_user}"):
                        st.session_state[fav_key] = selected_favs
                        st.success("Favoriler kaydedildi.")
                    if col_clear.button("Temizle", key=f"clear_{selected_user}"):
                        st.session_state[fav_key] = []
                        st.info("Favoriler temizlendi.")

                    # Göster: kaydedilmiş favoriler ve frekansları
                    if st.session_state[fav_key]:
                        favs = st.session_state[fav_key]
                        # sayıları hesapla
                        user_msgs = analiz_obj.df[analiz_obj.df['sender'] == selected_user]['message'].dropna().astype(str)
                        word_counter = Counter()
                        for m in user_msgs:
                            for w in analiz_obj._mesaji_temizle(m).split():
                                word_counter[w] += 1

                        fav_counts = [(w, word_counter.get(w, 0)) for w in favs]
                        df_favs = pd.DataFrame(fav_counts, columns=['Kelime', 'Frekans'])
                        st.write("**Kaydedilmiş Favori Kelimeler ve Frekansları**")
                        st.dataframe(df_favs, use_container_width=True)
                        # Basit görsel
                        fig_favs = px.bar(df_favs, x='Kelime', y='Frekans', title=f"{selected_user} - Favori Kelime Kullanımları")
                        st.plotly_chart(fig_favs, use_container_width=True)
                else:
                    st.info("Bu kullanıcı için favori kelime seçilebilecek veri bulunamadı.")
        else:
            st.info("Sohbette kullanıcı bulunamadı.")

    with tab2:
        st.subheader("Sohbet Yoğunluğu ve Zaman Eğilimleri")
        
        # Orijinal DataFrame üzerinde eksik olabilecek zaman sütunlarını oluştur
        df_base = analiz_obj.df.copy()
        if 'full_date' not in df_base.columns:
            df_base['full_date'] = pd.to_datetime(df_base['date'].astype(str) + ' ' + df_base['time'].astype(str), dayfirst=True, errors='coerce')
        if 'hour' not in df_base.columns:
            df_base['hour'] = df_base['full_date'].dt.hour
        df_base = df_base.dropna(subset=['full_date'])

        # 1. Günlere Göre Mesaj Sayısı (Line Chart)
        df_daily = df_base.groupby(df_base['full_date'].dt.date)['message'].count().reset_index()
        df_daily.columns = ['Tarih', 'Mesaj Sayısı']
        
        fig_daily = px.line(
            df_daily, 
            x='Tarih', 
            y='Mesaj Sayısı', 
            title="Sohbet Etkinliği (Günlük Trend)",
            markers=True
        )
        st.plotly_chart(fig_daily, use_container_width=True)

        # 2. Saate Göre Aktivite (Saatlik Isı Haritası)
        df_heatmap = df_base.groupby(['sender', 'hour'])['message'].count().reset_index()
        df_heatmap.columns = ['Kullanıcı', 'Saat', 'Mesaj Sayısı']
        
        fig_heat = px.density_heatmap(
            df_heatmap, 
            x="Saat", 
            y="Kullanıcı", 
            z="Mesaj Sayısı", 
            nbinsx=24, 
            title="Kullanıcıya Göre Saatlik Aktivite Yoğunluğu",
            color_continuous_scale="Viridis"
        )
        st.plotly_chart(fig_heat, use_container_width=True)
        
        # 3. Haftanın Günlerine Göre Aktivite
        day_order = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar']
        turkish_days = {'Monday': 'Pazartesi', 'Tuesday': 'Salı', 'Wednesday': 'Çarşamba', 'Thursday': 'Perşembe', 'Friday': 'Cuma', 'Saturday': 'Cumartesi', 'Sunday': 'Pazar'}
        
        df_dayofweek = df_base.copy()
        df_dayofweek['Gun'] = df_dayofweek['full_date'].dt.day_name().map(turkish_days)
        df_dayofweek_counts = df_dayofweek.groupby('Gun')['message'].count().reset_index()
        df_dayofweek_counts.columns = ['Gun', 'Mesaj Sayısı']
        df_dayofweek_counts['Gun'] = pd.Categorical(df_dayofweek_counts['Gun'], categories=day_order, ordered=True)
        df_dayofweek_counts.sort_values('Gun', inplace=True)
        
        fig_day = px.bar(
            df_dayofweek_counts, 
            x='Gun', 
            y='Mesaj Sayısı', 
            title="Haftanın Günlerine Göre Mesaj Dağılımı"
        )
        st.plotly_chart(fig_day, use_container_width=True)

    with tab3:
        st.subheader("En Çok Kullanılan Kelimeler")
        
        col_word1, col_word2 = st.columns(2)
        
        # Genel Kelimeler
        grup_top_kelimeler = analiz_obj.grup_en_cok_kullanilan_kelimeler(n=10)
        df_kelime = pd.DataFrame(grup_top_kelimeler, columns=['Kelime', 'Frekans'])
        fig_kelime = px.bar(
            df_kelime,
            x='Kelime',
            y='Frekans',
            title='Grup Geneli En Sık Kullanılan 10 Kelime',
            color='Frekans',
            color_continuous_scale='Sunsetdark'
        )
        col_word1.plotly_chart(fig_kelime, use_container_width=True)
        
        # Emoji Analizi
        emoji_analizi = analiz_obj.emoji_analizini_al()
        df_emoji = pd.DataFrame(emoji_analizi['en_cok_kullanilan_10_emoji'], columns=['Emoji', 'Sayı'])
        fig_emoji = px.pie(
            df_emoji, 
            values='Sayı', 
            names='Emoji', 
            title=f"Toplam {emoji_analizi['toplam_kullanilan_emoji']} Emoji İçindeki Dağılım",
            hole=.5
        )
        col_word2.plotly_chart(fig_emoji, use_container_width=True)
        
        st.subheader("Duygu Analizi (Olumsuz ve Sevgi Sözcükleri)")
        
        # Duygu Analizi Göstergesi (Gauge)
        ruh_analizi = analiz_obj.ruh_sagligi_analizi()
        
        col_duygu1, col_duygu2, col_duygu3 = st.columns(3)
        
        col_duygu1.metric("Toplam Olumsuz Kelime", ruh_analizi.get('toplam_hakaret_kelime_sayisi', 0))
        col_duygu2.metric("Toplam Sevgi Kelimesi", ruh_analizi.get('toplam_sevgi_kelime_sayisi', 0))
        col_duygu3.metric("Olumsuz/Sevgi Oranı", f"{ruh_analizi.get('hakaret_sevgi_orani', 0):.2f}")

        # Basit Risk Puanı Göstergesi
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=ruh_analizi.get('basit_risk_puani', 0),
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Basit Duygu/Risk Puanı (0: Düşük Risk, Yüksek: Yüksek Risk)"},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "#02075d"},
                'steps': [
                    {'range': [0, 10], 'color': "green"},
                    {'range': [10, 30], 'color': "yellow"},
                    {'range': [30, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': ruh_analizi.get('basit_risk_puani', 0)
                }
            }
        ))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        col_duygu4, col_duygu5 = st.columns(2)
        
        # Olumsuz Kelimeler
        df_hakaret = pd.DataFrame(ruh_analizi.get('analizdeki_en_cok_hakaretler', []), columns=['Kelime', 'Frekans'])
        fig_hakaret = px.bar(
            df_hakaret,
            x='Kelime',
            y='Frekans',
            title='En Sık Kullanılan Olumsuz Kelimeler',
            color_discrete_sequence=px.colors.qualitative.Dark24
        )
        col_duygu4.plotly_chart(fig_hakaret, use_container_width=True)

        # Sevgi Sözcükleri
        df_sevgi = pd.DataFrame(ruh_analizi.get('analizdeki_en_cok_sevgi_sozcukleri', []), columns=['Kelime', 'Frekans'])
        fig_sevgi = px.bar(
            df_sevgi,
            x='Kelime',
            y='Frekans',
            title='En Sık Kullanılan Sevgi Sözcükleri',
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        col_duygu5.plotly_chart(fig_sevgi, use_container_width=True)

if __name__ == "__main__":
    main()