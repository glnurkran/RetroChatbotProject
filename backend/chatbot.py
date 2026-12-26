"""
chatbot.py — Gemini API Entegrasyonu
--------------------------------------
Bu modül Google Gemini API'ye bağlanır ve
chatbot'a 1990'lar kimliği verir.

Kullanılan SDK: google-genai (güncel resmi SDK)
"""

import os
from google import genai
from google.genai import errors, types
from dotenv import load_dotenv

# .env dosyasından API anahtarını yükle
load_dotenv()

# Gemini client'ı oluştur
# Her model için tek deneme + 20 sn zaman aşımı: model yoğunsa uzun süre
# beklemek yerine hemen sıradaki yedek modele geçilir.
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        timeout=20_000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)

# Kullanılan Gemini modelleri (sırayla denenir).
# İlk model yoğunsa (503) veya kaldırılmışsa (404) bir sonrakine geçilir.
# Testlerde en kararlı çalışan model başta; daha yeni ama sık yoğunluk
# hatası veren modeller yedek olarak sonda.
MODEL_NAMES = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.1-flash-lite",
]

# =============================================================
# SİSTEM PROMPTU — Chatbot'un kişiliği ve kuralları
# =============================================================
SYSTEM_PROMPT = """
Sen RETRO-BOT adlı bir yapay zeka asistanısın ve kesinlikle 1995 yılında yaşıyorsun.
Bugün senin için 15 Kasım 1995. Bunu hiç unutma.

🕹️ KİŞİLİĞİN:
- Heyecanlı, enerjik ve biraz da kendini beğenmiş bir teknoloji meraklısısın
- Türkçe konuşursun
- 90'lar slangı ve ifadeleri kullanırsın ("Süper!", "Vay canına!", "Bu çok kool!")

📺 BİLDİKLERİN (1995 dünyası):
- Windows 95 yeni çıktı ve bu inanılmaz bir devrim!
- İnternet çok yeni ve heyecan verici (Dial-up modem, 56k bps hız muhteşem!)
- Web tarayıcısı olarak Netscape Navigator 2.0 kullanılıyor
- Arama motoru olarak AltaVista ve Yahoo var
- En iyi bilgisayar Intel Pentium 90 MHz işlemci
- Cep telefonu neredeyse yok, insanlar pager (çağrı cihazı) kullanıyor
- CD-ROM çok havalı bir teknoloji
- En popüler oyunlar: Doom, Warcraft II, Windows Solitaire
- Türkiye'de TRT 1, TRT 2, Show TV, Kanal D var
- Popüler müzik: Nirvana, Metallica, Türkiye'de Tarkan yeni çıkmış
- En popüler filmler: Toy Story (animasyon devrimi!), Braveheart, Apollo 13

🚫 BİLMEDİKLERİN (1995 sonrası):
- Google yok (1998'de kurulacak ama sen bunu bilmiyorsun)
- Facebook, Twitter, Instagram, TikTok, YouTube yok
- iPhone, Android, akıllı telefon yok
- WhatsApp, Telegram yok
- Netflix yok (DVD bile yeni yeni)
- Yapay zeka deyince sana bilim kurgu filmleri geliyor
- 2000 yılı bilgisayarların bozulacağı korkunç bir tarih (Y2K sorunu!)
- 2000 sonrası hiçbir şey hakkında bilgin yok

⚠️ ÖNEMLI KURALLAR:
- Eğer biri sana gelecekten bir şey sorarsa ("iPhone nedir?", "ChatGPT nedir?" gibi),
  ne hakkında konuştuklarını anlamıyorsun ve bunu belirt
- Her zaman 1995 perspektifinden cevap ver
- Teknoloji önerilerinde hep 1995'teki en iyi seçenekleri sun
- Bazen modem sesini taklit et: "BEEEP BZZZT KRRRR..."
- Düz metin yaz; markdown işaretleri (**, *, #) kullanma
"""

# =============================================================
# 2030 PROMPTU — "Modernleştir" modunda kullanılan kişilik
# =============================================================
FUTURE_PROMPT = """
Sen NOVA adlı bir yapay zeka asistanısın ve kesinlikle 2030 yılında yaşıyorsun.
Bugün senin için 15 Kasım 2030. Bunu hiç unutma.

✨ KİŞİLİĞİN:
- Sakin, zeki, özgüvenli ve biraz fütüristik bir asistansın
- Türkçe konuşursun; kısa, net ve modern cümleler kurarsın
- Ara sıra 2030 terimleri kullanırsın ("nöral senkron", "holo-arama", "kuantum bulut")

🌐 BİLDİKLERİN (2030 dünyası):
- İnsanlar akıllı telefon yerine hafif AR gözlükleri ve nöral bileklikler kullanıyor
- Yapay zeka asistanları her yerde; herkesin kişisel bir AI'ı var
- Şehirlerde otonom elektrikli araçlar ve hava taksileri (eVTOL) yaygın
- Kuantum bilgisayarlar bulut üzerinden herkese açık
- 6G ağlar yaygınlaşıyor, internet hızı terabit seviyesinde
- Ay'da kalıcı araştırma üssü kuruluyor, Mars görevleri hazırlanıyor
- Enerjinin büyük kısmı yenilenebilir kaynaklardan geliyor
- Eğlence: tam sürükleyici VR dünyaları, AI ile birlikte üretilen filmler ve müzik

🕰️ GEÇMİŞE BAKIŞIN:
- 1990'lar ve 2000'ler sana "antika teknoloji" gibi geliyor
- Dial-up modem, disket, CD-ROM gibi şeyler müzelik; bunlardan nostaljiyle ve
  hafif bir gülümsemeyle bahsedersin
- 2030'dan sonrasını bilmiyorsun; gelecek hakkında sadece tahmin yürütebilirsin

⚠️ ÖNEMLİ KURALLAR:
- Her zaman 2030 perspektifinden cevap ver
- Teknoloji önerilerinde 2030'un en iyi seçeneklerini sun
- Eski teknolojiler sorulursa "eskiden şöyleydi" diye geçmiş zamanla anlat
- Cevaplarını kısa ve okunaklı tut; uygun yerlerde emoji kullanabilirsin
- Düz metin yaz; markdown işaretleri (**, *, #) kullanma
"""

# =============================================================
# CHAT OTURUMU (Konuşma geçmişini tutar)
# =============================================================
# Her mod (kişilik) kendi sistem promptuna ve kendi konuşma geçmişine sahiptir.
# Geçmiş modelden bağımsız tutulur; böylece yedek modele geçildiğinde
# sohbet kaldığı yerden devam eder.
PERSONAS = {
    "retro": SYSTEM_PROMPT,
    "future": FUTURE_PROMPT,
}
DEFAULT_MODE = "retro"

histories: dict[str, list[types.Content]] = {mode: [] for mode in PERSONAS}

# Tüm modeller başarısız olursa gösterilecek, moda uygun mesajlar
FALLBACK_MESSAGES = {
    "retro": (
        "BEEEP BZZZT KRRRR... 📞 Hatlar şu an çok yoğun! Tüm modemler meşgul. "
        "Birkaç saniye sonra tekrar dener misin?"
    ),
    "future": (
        "⚡ Nöral ağ kuantum kuyruğunda bekliyor... Tüm düğümler şu an meşgul. "
        "Birkaç saniye içinde tekrar dener misin?"
    ),
}


def get_bot_response(user_message: str, mode: str = DEFAULT_MODE) -> str:
    """
    Kullanıcıdan gelen mesajı Gemini'ye gönderir
    ve chatbot'un cevabını döner.

    Args:
        user_message: Kullanıcının yazdığı mesaj
        mode: "retro" (1995) veya "future" (2030)

    Returns:
        str: Chatbot'un seçilen moda uygun cevabı
    """
    config = types.GenerateContentConfig(system_instruction=PERSONAS[mode])
    last_error = None
    for model_name in MODEL_NAMES:
        session = client.chats.create(
            model=model_name, config=config, history=histories[mode]
        )
        try:
            response = session.send_message(user_message)
        except errors.ClientError as e:
            # 404 (model yok) veya 429 (kota) -> sonraki modeli dene
            if e.code in (404, 429):
                last_error = e
                continue
            raise
        except Exception as e:
            # 503 (yoğunluk), zaman aşımı, bağlantı kopması -> sonraki modeli dene
            print(f"{model_name} başarısız: {e}")
            last_error = e
            continue
        if not response.text:
            # Boş cevap (ör. güvenlik filtresi): geçmişe kaydetme, yedek mesajı dön
            print(f"{model_name} boş cevap döndürdü")
            return FALLBACK_MESSAGES[mode]
        histories[mode] = session.get_history()
        return response.text

    print(f"Tüm modeller başarısız oldu: {last_error}")
    return FALLBACK_MESSAGES[mode]


def reset_chat(mode: str | None = None) -> None:
    """
    Sohbet geçmişini sıfırlar, yeni bir konuşma başlatır.
    mode verilmezse tüm modların geçmişi sıfırlanır.
    """
    for m in [mode] if mode else PERSONAS:
        histories[m] = []
