# 🕹️ RETRO-BOT 1995

Kendini 15 Kasım 1995'te yaşadığını sanan, Türkçe konuşan bir yapay zeka sohbet botu.
Tek tıkla 2030'a "zaman yolculuğu" yapıp fütüristik asistan **NOVA**'ya da dönüşebilir.

Backend **FastAPI**, yapay zeka tarafı **Google Gemini API**, arayüz ise saf HTML/CSS/JavaScript.

| 🕹️ RETRO-BOT · 1995 | ✨ NOVA · 2030 |
|---|---|
| ![1995 modu](docs/retro-1995.jpg) | ![2030 modu](docs/nova-2030.jpg) |

## ✨ Özellikler

- **İki kişilik / iki tema**
  - **Retro (1995):** Windows 95, 56K modem, Netscape… 90'lar Geocities görünümü ve argosu.
  - **Future (2030):** Modern, minimal arayüz ve geleceği anlatan NOVA.
- **Daktilo efekti** ile yazılan cevaplar.
- **Mod başına ayrı sohbet geçmişi** — bot konuşmanın bağlamını hatırlar.
- **Yedek model zinciri:** Bir Gemini modeli yoğunsa (503), zaman aşımına uğrarsa ya da
  kaldırılmışsa otomatik olarak sıradaki modele geçilir. Hepsi başarısız olursa moda
  uygun bir "hatlar meşgul" mesajı gösterilir.
- **Sohbeti sıfırlama** düğmesi.

## 📁 Proje Yapısı

```
RetroChatbotProject/
├── backend/
│   ├── main.py            # FastAPI uygulaması, API uç noktaları, frontend'i servis eder
│   ├── chatbot.py         # Gemini entegrasyonu, kişilikler, model yedekleme
│   ├── requirements.txt   # Python bağımlılıkları
│   └── .env.example       # API anahtarı şablonu
├── docs/                  # Ekran görüntüleri
└── frontend/
    ├── index.html
    ├── style.css
    └── script.js
```

## 🚀 Kurulum ve Çalıştırma

**Gereksinimler:** Python 3.10 veya üstü, bir [Google Gemini API anahtarı](https://aistudio.google.com/apikey).

1. **Depoyu indir**

   ```bash
   git clone https://github.com/glnurkran/RetroChatbotProject.git
   cd RetroChatbotProject
   ```

2. **Sanal ortam oluştur ve bağımlılıkları kur**

   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r backend/requirements.txt
   ```

3. **API anahtarını ayarla**

   `backend/.env.example` dosyasını `backend/.env` olarak kopyala ve kendi anahtarını yaz:

   ```
   GEMINI_API_KEY=senin_api_anahtarin
   ```

   > ⚠️ `.env` dosyası `.gitignore` içindedir; anahtarını asla GitHub'a gönderme.

4. **Sunucuyu başlat**

   ```bash
   cd backend
   uvicorn main:app --reload
   ```

5. Tarayıcıda **http://localhost:8000** adresini aç. 🎉

## 🔌 API

| Yöntem | Uç nokta | Açıklama |
|---|---|---|
| `GET` | `/` | Sohbet arayüzü |
| `GET` | `/health` | Sunucu durumu |
| `POST` | `/api/chat` | Mesaj gönderir. Gövde: `{"message": "Merhaba!", "mode": "retro"}` (`mode`: `retro` veya `future`) |
| `POST` | `/api/reset?mode=retro` | Sohbet geçmişini sıfırlar (`mode` verilmezse ikisini de) |

Etkileşimli API belgeleri: **http://localhost:8000/docs**

## ⚙️ Ayarlar

`backend/chatbot.py` içinde:

- `MODEL_NAMES` — Denenecek Gemini modelleri ve sırası.
- `timeout` — Her model için bekleme süresi (varsayılan 20 sn).
- `SYSTEM_PROMPT` / `FUTURE_PROMPT` — Botların kişilikleri.

## 📝 Notlar

- Sohbet geçmişi sunucu belleğinde tutulur: sunucu yeniden başlayınca silinir ve tüm
  kullanıcılar için ortaktır. Proje tek kişilik / yerel kullanım için tasarlanmıştır.
- Gemini tarafı yoğun olduğunda cevaplar gecikebilir; bu durumda bot yedek modellere geçer.

## 📄 Lisans

[MIT](LICENSE)
