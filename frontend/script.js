/**
 * script.js — Retro Chatbot Frontend Mantığı
 * -------------------------------------------
 * Bu dosya:
 * 1. Kullanıcının mesajını alır
 * 2. FastAPI backend'e gönderir (POST /api/chat)
 * 3. Gelen cevabı retro typewriter efektiyle gösterir
 */

// ============================================================
// AYARLAR
// ============================================================

// Backend API adresi — göreceli yol kullanıyoruz
// çünkü frontend artık FastAPI tarafından servis ediliyor
const API_URL = "";

// Typewriter efekti hızı (ms cinsinden — düşük = hızlı)
const TYPEWRITER_SPEED = 20;

// ============================================================
// MODLAR (1995 RETRO-BOT  <->  2030 NOVA)
// ============================================================

const MODES = {
    retro: {
        pageTitle: "RETRO-BOT 1995 :: Yapay Zeka Asistanı",
        toggleText: "🚀 MODERNLEŞTİR",
        warpText: "2030 → 1995",
        botLabel: "▶ RETRO-BOT [1995]:",
        userLabel: "▶ SEN:",
        inputLabel: "C:\\>",
        placeholder: "Mesajınızı buraya yazın ve ENTER'a basın...",
        sendText: "GÖNDER ►",
        resetText: "🔄 YENİ SOHBET BAŞLAT (SİSTEMİ YENİDEN BAŞLAT)",
        typingText: "▶ RETRO-BOT yazıyor... BZZZT... ▌",
        greeting:
            "Merhaba! Ben RETRO-BOT! 🖥️ Bugün 15 Kasım 1995 ve ben Windows 95'in " +
            "harikalarını keşfediyorum! Bana her şeyi sorabilirsin! " +
            "BEEEP BZZZT KRRRR... Bağlantı kuruldu! ✅",
        resetGreeting:
            "🔄 SİSTEM YENIDEN BAŞLATILIYOR... BEEEP BZZZT KRRRR... " +
            "Merhaba! Ben RETRO-BOT! Yeni bir sohbet başladı! " +
            "Bugün hâlâ 15 Kasım 1995! 🖥️",
        errorPrefix:
            "⚠️ BAĞLANTI HATASI! MODEM BAĞLANTISI KESİLDİ! " +
            "BEEEP BZZZT... Lütfen sunucunun çalıştığından emin olun. Hata: ",
        resetConfirm: "Sohbeti sıfırlamak istediğinize emin misiniz?",
    },
    future: {
        pageTitle: "NOVA · 2030 Yapay Zeka Asistanı",
        toggleText: "📼 1995'E DÖN",
        warpText: "1995 → 2030",
        botLabel: "NOVA",
        userLabel: "Sen",
        inputLabel: "✦",
        placeholder: "NOVA'ya bir şey sor...",
        sendText: "Gönder ↑",
        resetText: "Yeni sohbet",
        typingText: "NOVA düşünüyor…",
        greeting:
            "Merhaba, ben NOVA ✨ Bugün 15 Kasım 2030. Nöral senkron tamamlandı " +
            "ve tüm cihazların bağlı. Sana nasıl yardımcı olabilirim?",
        resetGreeting:
            "Yeni bir oturum başlattım ✨ Önceki konuşma belleğimden temizlendi. " +
            "Ne konuşmak istersin?",
        errorPrefix: "⚠️ Bağlantı kurulamadı. Lütfen sunucunun çalıştığından emin ol. Hata: ",
        resetConfirm: "Yeni bir sohbet başlatılsın mı?",
    },
};

// Seçili mod tarayıcıda saklanır, sayfa yenilense de korunur
let currentMode = localStorage.getItem("chatMode") === "future" ? "future" : "retro";

// ============================================================
// SAYFA YÜKLENDIĞINDE ÇALIŞIR
// ============================================================

document.addEventListener("DOMContentLoaded", () => {
    // Kayıtlı modu uygula ve karşılama mesajını göster
    applyMode(currentMode);
    addBotMessage(MODES[currentMode].greeting);

    // Enter tuşuyla mesaj gönderme
    document.getElementById("messageInput").addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            sendMessage();
        }
    });

    // Hit counter'ı başlat
    startHitCounter();
});

// ============================================================
// MESAJ GÖNDERME FONKSİYONU
// ============================================================

async function sendMessage() {
    const input = document.getElementById("messageInput");
    const message = input.value.trim();

    // Boş mesaj kontrolü; zaman yolculuğu animasyonu sürerken gönderme
    if (!message || document.getElementById("modeToggle").disabled) return;

    // Kullanıcı mesajını ekrana ekle
    addUserMessage(message);

    // Input'u temizle; cevap gelene kadar gönderme, mod değiştirme
    // ve sıfırlama düğmelerini kilitle (cevap yanlış ekrana düşmesin)
    input.value = "";
    setChatLocked(true);

    // "Yazıyor..." göstergesi
    showTypingIndicator();

    try {
        // ---- FastAPI'ye POST isteği ----
        const response = await fetch(`${API_URL}/api/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: message, mode: currentMode })
        });

        // HTTP hata kontrolü
        if (!response.ok) {
            throw new Error(`Sunucu hatası: ${response.status}`);
        }

        // Cevabı JSON olarak al
        const data = await response.json();

        // "Yazıyor..." göstergesini kaldır
        hideTypingIndicator();

        // Cevabı typewriter efektiyle göster
        addBotMessage(data.response);

    } catch (error) {
        hideTypingIndicator();
        addBotMessage(MODES[currentMode].errorPrefix + error.message);
        console.error("API Hatası:", error);
    } finally {
        // Kontrolleri yeniden aktif et
        setChatLocked(false);
        input.focus();
    }
}

/**
 * Cevap beklenirken input ve düğmeleri kilitler / açar
 */
function setChatLocked(locked) {
    for (const id of ["messageInput", "sendBtn", "modeToggle", "resetBtn"]) {
        document.getElementById(id).disabled = locked;
    }
}

// ============================================================
// SOHBET SIFIRLAMA
// ============================================================

async function resetChat() {
    if (!confirm(MODES[currentMode].resetConfirm)) return;

    await resetBackend(currentMode);
    clearChatWindow();
    addBotMessage(MODES[currentMode].resetGreeting);
}

/**
 * Backend'deki sohbet geçmişini (sadece verilen mod için) sıfırlar
 */
async function resetBackend(mode) {
    try {
        await fetch(`${API_URL}/api/reset?mode=${mode}`, { method: "POST" });
    } catch (error) {
        console.warn("Reset isteği gönderilemedi:", error);
    }
}

/**
 * Chat penceresindeki mesajları siler
 * ("yazıyor..." göstergesi korunur)
 */
function clearChatWindow() {
    document.querySelectorAll("#chatWindow .message").forEach((el) => el.remove());
}

// ============================================================
// MODERNLEŞTİR / 1995'E DÖN
// ============================================================

async function toggleMode() {
    const toggleBtn = document.getElementById("modeToggle");
    if (toggleBtn.disabled) return;
    toggleBtn.disabled = true;

    const nextMode = currentMode === "retro" ? "future" : "retro";

    // Zaman yolculuğu efekti
    const warp = document.getElementById("timeWarp");
    document.getElementById("timeWarpText").textContent = MODES[nextMode].warpText;
    warp.classList.add("active");

    // Yeni mod temiz bir sohbetle başlar
    await Promise.all([resetBackend(nextMode), wait(600)]);

    currentMode = nextMode;
    localStorage.setItem("chatMode", currentMode);
    applyMode(currentMode);
    clearChatWindow();
    hideTypingIndicator();
    addBotMessage(MODES[currentMode].greeting);

    await wait(500);
    warp.classList.remove("active");
    toggleBtn.disabled = false;
}

/**
 * Seçilen modun temasını ve metinlerini sayfaya uygular
 */
function applyMode(mode) {
    const m = MODES[mode];
    document.body.classList.toggle("future", mode === "future");
    document.title = m.pageTitle;
    document.getElementById("modeToggle").textContent = m.toggleText;
    document.querySelector(".input-label").textContent = m.inputLabel;
    document.getElementById("messageInput").placeholder = m.placeholder;
    document.getElementById("sendBtn").textContent = m.sendText;
    document.getElementById("resetBtn").textContent = m.resetText;
    document.getElementById("typingIndicator").textContent = m.typingText;
}

function wait(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
}

// ============================================================
// YARDIMCI FONKSİYONLAR
// ============================================================

/**
 * Chat penceresine KULLANICI mesajı ekler
 */
function addUserMessage(text) {
    const chatWindow = document.getElementById("chatWindow");

    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", "user");

    messageDiv.innerHTML = `
        <div class="msg-label">${MODES[currentMode].userLabel}</div>
        <div class="msg-text">${escapeHTML(text)}</div>
    `;

    chatWindow.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Chat penceresine BOT mesajı ekler (typewriter efektiyle)
 */
function addBotMessage(text) {
    const chatWindow = document.getElementById("chatWindow");

    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", "bot");

    const label = document.createElement("div");
    label.classList.add("msg-label");
    label.textContent = MODES[currentMode].botLabel;

    const content = document.createElement("div");
    content.classList.add("msg-text");

    messageDiv.appendChild(label);
    messageDiv.appendChild(content);
    chatWindow.appendChild(messageDiv);

    // Typewriter efekti
    typewriterEffect(content, text);
}

/**
 * Typewriter (daktiyo) efekti — metni yavaşça yazar
 */
function typewriterEffect(element, text, index = 0) {
    if (index < text.length) {
        element.textContent += text.charAt(index);
        scrollToBottom();
        setTimeout(() => typewriterEffect(element, text, index + 1), TYPEWRITER_SPEED);
    }
}

/**
 * Chat penceresini en alta kaydırır
 */
function scrollToBottom() {
    const chatWindow = document.getElementById("chatWindow");
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

/**
 * "Yazıyor..." göstergesini gösterir
 */
function showTypingIndicator() {
    const indicator = document.getElementById("typingIndicator");
    indicator.classList.add("show");
    scrollToBottom();
}

/**
 * "Yazıyor..." göstergesini gizler
 */
function hideTypingIndicator() {
    const indicator = document.getElementById("typingIndicator");
    indicator.classList.remove("show");
}

/**
 * XSS saldırılarına karşı HTML karakterlerini kaçırır
 */
function escapeHTML(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// ============================================================
// SAHTE HIT COUNTER (90'lar havasında!)
// ============================================================

function startHitCounter() {
    // Başlangıç sayısı (sanki çok ziyaretçi varmış gibi!)
    let count = Math.floor(Math.random() * 50000) + 10000;
    const display = document.getElementById("hitCount");

    // Sayacı güncelle
    function updateCounter() {
        display.textContent = String(count).padStart(7, "0");
        count++;
        // Rastgele aralıklarla artır (1-5 saniye)
        setTimeout(updateCounter, Math.random() * 4000 + 1000);
    }

    updateCounter();
}
