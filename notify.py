# -*- coding: utf-8 -*-
# Telegram bildirim (metin + foto)
import requests
import monitor_config as cfg

API = "https://api.telegram.org/bot%s/%s"

def _ready():
    return ("BURAYA" not in str(cfg.TELEGRAM_BOT_TOKEN)
            and "BURAYA" not in str(cfg.TELEGRAM_CHAT_ID))

def send_message(text):
    if not _ready():
        print("[telegram] TOKEN/CHAT_ID ayarli degil, mesaj atlandi:", text)
        return False
    try:
        r = requests.post(API % (cfg.TELEGRAM_BOT_TOKEN, "sendMessage"),
                          data={"chat_id": cfg.TELEGRAM_CHAT_ID, "text": text},
                          timeout=15)
        if r.status_code != 200:
            print("[telegram] mesaj hatasi:", r.status_code, r.text[:120])
        return r.status_code == 200
    except Exception as e:
        print("[telegram] mesaj hatasi:", e)
        return False

def send_photo(jpg_bytes, caption=""):
    if not _ready():
        print("[telegram] TOKEN/CHAT_ID ayarli degil, foto atlandi.")
        return False
    try:
        files = {"photo": ("olay.jpg", jpg_bytes, "image/jpeg")}
        data = {"chat_id": cfg.TELEGRAM_CHAT_ID, "caption": caption}
        r = requests.post(API % (cfg.TELEGRAM_BOT_TOKEN, "sendPhoto"),
                          data=data, files=files, timeout=30)
        if r.status_code != 200:
            print("[telegram] foto hatasi:", r.status_code, r.text[:120])
        return r.status_code == 200
    except Exception as e:
        print("[telegram] foto hatasi:", e)
        return False
