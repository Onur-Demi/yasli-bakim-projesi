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

# ===================== CANLI YAYIN (tarayicidan izleme) =====================
#  Tarayicidan canli izlemek icin: STREAM_ENABLE = True yap ve bir SIFRE belirle.
#  Gerekli paket:  pip3 install flask
#  Ayni ag (LAN) icindeyken:   http://<jetson-ip>:5000/
#  Internetten (statik IP YOK) izlemek icin Tailscale/Cloudflare -> bkz. README.
STREAM_ENABLE = True              # canli yayin acik mi
STREAM_HOST = "0.0.0.0"           # tum ag arayuzlerinde dinle
STREAM_PORT = 5000                # tarayici adresi: http://<ip>:5000/
STREAM_USER = "izle"              # giris kullanici adi
STREAM_PASS = "BURAYA_SIFRE"      # giris sifresi (BOS birakma!)
STREAM_FPS = 12                   # yayin FPS siniri (Jetson'i yormamak icin)
STREAM_JPEG_QUALITY = 70          # 1-100 (dusuk = daha az bant genisligi)
