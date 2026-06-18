# Yaşlı Bakım İzleme Sistemi (Jetson Nano + IMX219)

Jetson Nano ve IMX219 MIPI kamera ile çalışan, bir kişiyi izleyip **düşme** veya
**uzun süre hareketsizlik** durumunda **Telegram'a fotoğraflı uyarı** gönderen
ev yapımı bakım sistemi.

> ⚠️ **Uyarı:** Bu bir yardımcı sistemdir, tıbbi cihaz değildir. Tek başına
> güvenlik önlemi olarak kullanılmamalıdır. Düşme algılama sezgisel (kutu oranı)
> yöntemiyle çalışır; yanlış alarm verebilir veya bazı olayları kaçırabilir.

## Özellikler
- 👤 İnsan tespiti ve takibi (MobileNet-SSD)
- 🤸 Düşme algılama (yatay konumda yerde kalma)
- 😴 Hareketsizlik algılama (varsayılan 3 saat)
- 📲 Telegram'a olay anı fotoğrafıyla uyarı
- 👥 Yalnızca tek kişi varken izleme (bakıcı/ziyaretçi varken alarm durur)
- 🖥️ Ekranlı canlı pencere **veya** ekransız (headless) 7/24 çalışma
- 🔁 systemd ile açılışta otomatik başlatma

## Gereksinimler
- NVIDIA Jetson Nano (JetPack), IMX219 MIPI kamera (`/dev/video0`)
- Python 3, OpenCV (GStreamer destekli), `requests`, `numpy`
- İnternet bağlantısı (Telegram için)

## Kurulum
```bash
# 1) Ayar dosyasini olustur ve kendi bilgilerini gir
cp monitor_config.example.py monitor_config.py
#   -> TELEGRAM_BOT_TOKEN ve TELEGRAM_CHAT_ID degerlerini doldur
#   (Bot: @BotFather /newbot ile olusturulur; chat id icin: python3 get_chat_id.py)

# 2) Canli (ekranli) calistir
python3 elderly_monitor.py        # pencerede 'q' ile cikis

# 3) Ekransiz (headless) calistir
MONITOR_HEADLESS=1 python3 elderly_monitor.py
```

## Açılışta otomatik başlatma (systemd)
```bash
sudo cp yasli-bakim.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now yasli-bakim.service
systemctl status yasli-bakim.service
```
> Not: Servis dosyasındaki yollar `/home/demirci/` içindir; farklı kullanıcıda
> `User=` ve `ExecStart`/`WorkingDirectory` yollarını güncelleyin.

## Dosyalar
| Dosya | Görev |
|------|------|
| `elderly_monitor.py` | Ana sistem (tespit + düşme + hareketsizlik + uyarı) |
| `monitor_config.example.py` | Ayar şablonu (kopyalayıp `monitor_config.py` yap) |
| `notify.py` | Telegram bildirim (metin + foto) |
| `get_chat_id.py` | Telegram CHAT_ID bulma yardımcısı |
| `yasli-bakim.service` | systemd otomatik başlatma servisi |
| `start_monitor.sh` | Masaüstünden elle başlatma scripti |
| `motion_detect.py` | (eski) basit hareket algılama denemesi |
| `person_detect.py` | (eski) sadece insan tanıma denemesi |
| `models/` | MobileNet-SSD model dosyaları |

## Güç / Performans (Jetson Nano)
- MAXN için: `sudo nvpmodel -m 0 && sudo jetson_clocks`
- 7/24 kararlılık için micro-USB yerine **5V/4A barrel-jack + J48 jumper** önerilir
  (MAXN + kamera yükü micro-USB'nin ~2A sınırını aşıp over-current koruması tetikleyebilir).
