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
- 🌐 **Tarayıcıdan canlı izleme** (tespit kutuları + durum yazısı ile, şifre korumalı)
- 🔁 systemd ile açılışta otomatik başlatma

## Gereksinimler
- NVIDIA Jetson Nano (JetPack), IMX219 MIPI kamera (`/dev/video0`)
- Python 3, OpenCV (GStreamer destekli), `requests`, `numpy`
- (İsteğe bağlı) Tarayıcıdan canlı izleme için `flask` (`pip3 install flask`)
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

## 🌐 Tarayıcıdan canlı izleme

Sistem, ana döngünün çizdiği kareyi (insan kutuları + durum yazısı) bir web
adresinde **MJPEG** olarak yayınlar. Kamera tek kez açılır; yayın yalnızca o
görüntüyü gösterir, düşme/hareketsizlik algılamayı etkilemez.

```bash
# 1) Flask kur (yayın için gerekli; kurulu değilse sistem yine çalışır, yayın kapalı kalır)
pip3 install flask

# 2) monitor_config.py içinde yayını aç ve MUTLAKA bir şifre belirle:
#    STREAM_ENABLE = True
#    STREAM_PASS   = "guclu-bir-sifre"

# 3) Sistemi başlat (headless de olur)
MONITOR_HEADLESS=1 python3 elderly_monitor.py
```

**Aynı ağdayken (ev Wi-Fi'si):** tarayıcıdan `http://<jetson-ip>:5000/` aç,
kullanıcı adı `izle` ve belirlediğin şifre ile gir. Jetson'un IP'sini öğrenmek:
`hostname -I`.

> ⚠️ `STREAM_PASS` boş bırakılırsa yayın **şifresiz** olur. Yaşlı odası
> izlendiği için şifreyi mutlaka belirle.

### İnternetten izleme — statik IP YOK (Tailscale / Cloudflare Tunnel)

Statik IP, port yönlendirme ya da modem ayarı **gerekmez**. İki seçenek:

#### Seçenek A — Tailscale (önerilen: özel ve güvenli)
Cihazlarını şifreli bir özel ağda buluşturan bir mesh-VPN. Yayın internete
**açılmaz**; sadece kendi hesabındaki cihazlar görür.

```bash
# Jetson'da:
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up        # cikan linki tarayicida ac, hesabinla giris yap
tailscale ip -4          # Jetson'un 100.x.x.x ozel IP'sini verir
```
İzleyeceğin telefon/bilgisayara da Tailscale kur, **aynı hesapla** giriş yap.
Sonra tarayıcıdan: `http://100.x.x.x:5000/` (Jetson'un Tailscale IP'si).
- ✅ Özel, şifreli, ücretsiz (kişisel kullanım), port açmak yok.
- ⚠️ İzleyen cihaza da Tailscale kurup giriş yapmak gerekir.

#### Seçenek B — Cloudflare Tunnel (herhangi bir tarayıcıdan link ile)
Jetson'dan Cloudflare'e dışa bağlantı açar ve sana herkese açık bir `https://`
linki verir. İzleyen cihaza uygulama gerekmez.

```bash
# Jetson'da (ARM64) cloudflared kur:
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64 -o cloudflared
chmod +x cloudflared && sudo mv cloudflared /usr/local/bin/

# Hizli (deneme) tunel — her calistirmada degisen bir https linki verir:
cloudflared tunnel --url http://localhost:5000
```
Çıkan `https://...trycloudflare.com` linkini herhangi bir tarayıcıda aç.
- ✅ Her cihaz/tarayıcıdan açılır, uygulama gerekmez.
- ⚠️ Link herkese açıktır → **STREAM_PASS şifresi şart** (kalıcı/özel kullanım
  için Cloudflare hesabı + named tunnel + Cloudflare Access önerilir).

**Hangisi bize uygun?** Yaşlı odası izlendiği ve mahremiyet önemli olduğu için
**Tailscale** önerilir (yayın hiç internete açılmaz). Birden çok kişiyle kolay
paylaşım gerekiyorsa Cloudflare Tunnel'i şifreyle kullan.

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
| `stream_server.py` | Tarayıcıdan canlı izleme (MJPEG, şifre korumalı) |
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
