# -*- coding: utf-8 -*-
# ============================================================
#  CANLI YAYIN SUNUCUSU  (tarayicidan izleme)
#  - elderly_monitor.py'nin cizdigi kareyi (kutular + durum yazisi ile)
#    MJPEG olarak bir web adresinde yayinlar.
#  - Kamera TEK kez acilir; bu modul sadece ana donguden gelen kareyi gosterir.
#  - Sifre korumasi (HTTP Basic Auth) vardir.
#
#  Disaridan (internetten) erismek icin Tailscale veya Cloudflare Tunnel
#  kullanilir (bkz. README "Internetten izleme" bolumu). Statik IP GEREKMEZ.
#
#  NOT: Flask kurulu degilse sistem CALISMAYA DEVAM eder, sadece yayin kapali kalir.
#       Kurmak icin:  pip3 install flask
# ============================================================
import threading
import base64
import time

import cv2

# Ana donguden gelen en son kare (numpy BGR) burada paylasilir.
_lock = threading.Lock()
_latest = None          # son cizilmis kare
_running = False        # yayin sunucusu ayakta mi
_started = False        # bir kez baslatildi mi


def update_frame(frame):
    """Ana dongu her karede bunu cagirir. Cizimli (kutu+yazi) kareyi gonderir."""
    global _latest
    if not _running:
        return
    with _lock:
        # kopya: ana dongu kareyi degistirirken yayin yarim kare gostermesin
        _latest = frame.copy()


def _check_auth(user, pwd, want_user, want_pwd):
    return user == want_user and pwd == want_pwd


def start(cfg):
    """Yayin sunucusunu ayri bir thread'de baslatir.
    cfg: monitor_config modulu. Geriye yayin acildi mi (bool) doner."""
    global _running, _started

    if not getattr(cfg, "STREAM_ENABLE", False):
        return False
    if _started:
        return _running

    try:
        from flask import Flask, Response, request
    except Exception:
        print("[YAYIN] Flask kurulu degil -> canli yayin KAPALI. "
              "Acmak icin: pip3 install flask")
        return False

    host = getattr(cfg, "STREAM_HOST", "0.0.0.0")
    port = int(getattr(cfg, "STREAM_PORT", 5000))
    want_user = getattr(cfg, "STREAM_USER", "izle")
    want_pwd = getattr(cfg, "STREAM_PASS", "")
    fps_cap = float(getattr(cfg, "STREAM_FPS", 12))
    jpeg_q = int(getattr(cfg, "STREAM_JPEG_QUALITY", 70))

    if not want_pwd:
        print("[YAYIN] UYARI: STREAM_PASS bos! Yayin SIFRESIZ. "
              "monitor_config.py icinde STREAM_PASS belirleyin.")

    app = Flask(__name__)

    def _authorized():
        if not want_pwd:
            return True            # sifre belirlenmemis -> acik (uyari yukarida)
        auth = request.authorization
        return auth and _check_auth(auth.username, auth.password,
                                    want_user, want_pwd)

    def _deny():
        return Response(
            "Yetki gerekli", 401,
            {"WWW-Authenticate": 'Basic realm="Yasli Bakim Izleme"'})

    PAGE = (
        "<!doctype html><html lang='tr'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Yasli Bakim - Canli</title>"
        "<style>body{margin:0;background:#111;color:#eee;font-family:sans-serif;"
        "text-align:center}h3{padding:10px;margin:0}"
        "img{max-width:100%;height:auto;display:block;margin:0 auto}</style>"
        "</head><body><h3>Yasli Bakim Izleme - Canli Yayin</h3>"
        "<img src='/video' alt='canli goruntu'></body></html>"
    )

    @app.route("/")
    def index():
        if not _authorized():
            return _deny()
        return PAGE

    @app.route("/video")
    def video():
        if not _authorized():
            return _deny()

        def gen():
            min_dt = 1.0 / max(fps_cap, 1.0)
            last = 0.0
            enc = [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_q]
            while True:
                now = time.time()
                if now - last < min_dt:
                    time.sleep(min_dt - (now - last))
                last = time.time()
                with _lock:
                    frame = None if _latest is None else _latest
                if frame is None:
                    time.sleep(0.05)
                    continue
                ok, buf = cv2.imencode(".jpg", frame, enc)
                if not ok:
                    continue
                yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                       + buf.tobytes() + b"\r\n")

        return Response(gen(),
                        mimetype="multipart/x-mixed-replace; boundary=frame")

    def _run():
        # Flask'in kendi gelistirme sunucusu; tek izleyici icin yeterli.
        app.run(host=host, port=port, threaded=True,
                debug=False, use_reloader=False)

    _running = True
    _started = True
    t = threading.Thread(target=_run, daemon=True)
    t.start()
    print("[YAYIN] Canli yayin acik -> http://<cihaz-ip>:%d/  (kullanici: %s)"
          % (port, want_user))
    return True
