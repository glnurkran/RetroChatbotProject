"""
main.py — FastAPI Uygulaması
-------------------------------
Retro Chatbot'un backend API'si.
Bu dosya HTTP isteklerini karşılar,
chatbot modülüne yönlendirir ve
frontend dosyalarını da servis eder.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Literal
import os
from chatbot import get_bot_response, reset_chat

# =============================================================
# FastAPI UYGULAMASI
# =============================================================
app = FastAPI(
    title="🕹️ Retro Chatbot API",
    description="1995 yılında yaşayan yapay zeka asistanı",
    version="1.0.0"
)

# CORS Ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Frontend klasörünün yolu (backend/ klasörünün bir üstü)
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend")

# Frontend statik dosyalarını /static altında sun
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# =============================================================
# VERİ MODELLERİ (Pydantic)
# =============================================================

# Desteklenen chatbot modları
Mode = Literal["retro", "future"]


class ChatRequest(BaseModel):
    """Kullanıcıdan gelen mesaj modeli"""
    message: str               # Kullanıcının yazdığı mesaj
    mode: Mode = "retro"       # "retro" (1995) veya "future" (2030)

    class Config:
        json_schema_extra = {
            "example": {"message": "Merhaba! En iyi bilgisayar hangisi?"}
        }


class ChatResponse(BaseModel):
    """Chatbot'un döndürdüğü cevap modeli"""
    response: str              # Chatbot'un cevabı
    status: str = "success"   # İşlem durumu


# =============================================================
# API ENDPOINT'LERİ
# =============================================================

@app.get("/")
def serve_frontend():
    """
    Ana sayfa — frontend/index.html dosyasını döner.
    Tarayıcıdan http://localhost:8000 adresine girilince chatbot açılır.
    """
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/health")
def health_check():
    """API sağlık kontrolü."""
    return {
        "status": "online",
        "message": "🕹️ RETRO-BOT 1995 çevrimiçi ve hazır!",
        "year": 1995
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Ana sohbet endpoint'i.
    
    Kullanıcının mesajını alır, Gemini API'ye gönderir
    ve 1990'lar tarzı cevabı döner.
    
    Args:
        request: Kullanıcı mesajını içeren ChatRequest nesnesi
        
    Returns:
        ChatResponse: Chatbot'un cevabını içeren yanıt
    """
    # Boş mesaj kontrolü
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Mesaj boş olamaz!")

    # Gemini'den cevap al
    bot_response = get_bot_response(request.message, request.mode)
    
    return ChatResponse(response=bot_response)


@app.post("/api/reset")
def reset(mode: Mode | None = None):
    """
    Sohbet geçmişini sıfırlar.
    Yeni bir konuşma başlatmak için kullanılır.
    ?mode=retro veya ?mode=future verilirse sadece o modun geçmişi sıfırlanır.
    """
    reset_chat(mode)
    return {"status": "success", "message": "Sohbet sıfırlandı! Yeni bir konuşma başlıyor..."}


# =============================================================
# ÇALIŞTIRMA (Doğrudan bu dosya çalıştırılırsa)
# =============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
