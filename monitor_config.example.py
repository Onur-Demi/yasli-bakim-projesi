# -*- coding: utf-8 -*-
# ORNEK AYAR DOSYASI
# Kullanim: bu dosyayi 'monitor_config.py' adiyla kopyala ve kendi bilgilerini gir:
#     cp monitor_config.example.py monitor_config.py
# Gercek monitor_config.py .gitignore ile repoya YUKLENMEZ (token gizli kalir).

# ===================== TELEGRAM =====================
#  1) Telegram'da @BotFather'a yaz -> /newbot -> isim/kullanici adi ver -> TOKEN alirsin.
#  2) Olusturdugun BOTA bir mesaj at.
#  3) python3 get_chat_id.py  calistir -> CHAT_ID'yi ogren.
TELEGRAM_BOT_TOKEN = "BURAYA_BOT_TOKEN"
TELEGRAM_CHAT_ID   = "BURAYA_CHAT_ID"

# ===================== DAVRANIS =====================
INACTIVITY_SECONDS = 3 * 3600     # 3 saat hareketsizlik -> uyari
FALL_CONFIRM_SECONDS = 6.0        # yatay konumda bu kadar saniye -> dusme
ALERT_COOLDOWN_SECONDS = 600      # iki uyari arasi minimum bekleme
ONLY_WHEN_ALONE = True            # yalnizca tek kisi varken izle

# ===================== HASSASIYET =====================
PERSON_CONF_THRESH = 0.45
MOVE_THRESH = 0.015
UPRIGHT_ASPECT = 1.10
HORIZONTAL_ASPECT = 0.72

# ===================== KAMERA =====================
FLIP_METHOD = 2                   # 2 = 180 derece dondur
CAM_WIDTH = 1280
CAM_HEIGHT = 720

# ===================== UYARI FOTOGRAFI =====================
SEND_PHOTO = True                 # olay anini Telegram'a foto olarak gonder
SAVE_SNAPSHOT = True              # ayrica snapshots/ klasorune kaydet
