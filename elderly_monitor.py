#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  YASLI BAKIM IZLEME SISTEMI  (Jetson Nano + IMX219)
#  - Insan tespiti (MobileNet-SSD)
#  - Kisiyi yazilimsal takip
#  - DUSME algilama (yatay konumda yerde kalma)
#  - HAREKETSIZLIK algilama (uzun sure hareket etmeme)
#  - Telegram'a uyari (olay fotografi ile)
#
#  NOT: Bu ev yapimi bir yardimci sistemdir, tibbi cihaz degildir.
#       Tek basina guvenlik onlemi olarak kullanilmamalidir.
# ============================================================
import cv2
import numpy as np
import time
import os
import monitor_config as cfg
import notify as tg
import stream_server as stream

MODEL_DIR = "/home/demirci/models"
PROTO   = MODEL_DIR + "/MobileNetSSD_deploy.prototxt"
WEIGHTS = MODEL_DIR + "/MobileNetSSD_deploy.caffemodel"
PERSON_CLASS = 15   # MobileNet-SSD VOC: person

def pipeline():
    return (
        "nvarguscamerasrc sensor-id=0 ! "
        "video/x-raw(memory:NVMM),width=%d,height=%d,framerate=30/1 ! "
        "nvvidconv flip-method=%d ! "
        "video/x-raw,format=BGRx ! videoconvert ! "
        "video/x-raw,format=BGR ! appsink drop=1 max-buffers=1"
        % (cfg.CAM_WIDTH, cfg.CAM_HEIGHT, cfg.FLIP_METHOD)
    )

def detect_people(net, frame):
    h, w = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5, swapRB=False)
    net.setInput(blob)
    det = net.forward()
    boxes = []
    for i in range(det.shape[2]):
        conf = det[0, 0, i, 2]
        cls = int(det[0, 0, i, 1])
        if cls == PERSON_CLASS and conf >= cfg.PERSON_CONF_THRESH:
            box = det[0, 0, i, 3:7] * np.array([w, h, w, h])
            x1, y1, x2, y2 = box.astype("int")
            boxes.append((x1, y1, x2, y2, float(conf)))
    return boxes

def biggest(boxes):
    # takip edilecek kisi: en buyuk kutu (kameraya en yakin/en belirgin)
    best, area = None, 0
    for b in boxes:
        a = (b[2] - b[0]) * (b[3] - b[1])
        if a > area:
            area, best = a, b
    return best

class Monitor:
    def __init__(self, frame_h):
        self.frame_h = frame_h
        self.last_move_time = time.time()      # son anlamli hareket ani
        self.horiz_since = None                # yatay konuma ne zaman gecti
        self.prev_center = None
        self.last_fall_alert = 0
        self.last_inact_alert = 0

    def update(self, box, frame_w, frame_h):
        """box: (x1,y1,x2,y2,conf) veya None. Geriye (durum, dusme_mu, hareketsiz_mi)."""
        now = time.time()
        fall = False
        inactive = False
        status = "izleniyor"

        if box is None:
            # kisi gorunmuyor -> yatay sayaci sifirla (yanlis dusme olmasin)
            self.horiz_since = None
            return "kisi yok", False, False

        x1, y1, x2, y2, _ = box
        w = max(x2 - x1, 1)
        h = max(y2 - y1, 1)
        aspect = h / float(w)                  # dik > 1, yatay < 1
        cx = (x1 + x2) / 2.0 / frame_w
        cy = (y1 + y2) / 2.0 / frame_h
        center = (cx, cy)

        # ---- HAREKET olcumu ----
        if self.prev_center is not None:
            move = ((center[0] - self.prev_center[0]) ** 2 +
                    (center[1] - self.prev_center[1]) ** 2) ** 0.5
            if move >= cfg.MOVE_THRESH:
                self.last_move_time = now      # hareket var -> sayaci sifirla
        self.prev_center = center

        # ---- DUSME algilama ----
        if aspect <= cfg.HORIZONTAL_ASPECT:
            # yatay konum
            if self.horiz_since is None:
                self.horiz_since = now
            elif now - self.horiz_since >= cfg.FALL_CONFIRM_SECONDS:
                fall = True
                status = "DUSME!"
        elif aspect >= cfg.UPRIGHT_ASPECT:
            # net ayakta -> yatay sayaci sifirla
            self.horiz_since = None
            status = "ayakta"
        else:
            status = "oturuyor/egiliyor"

        # ---- HAREKETSIZLIK algilama ----
        still_for = now - self.last_move_time
        if still_for >= cfg.INACTIVITY_SECONDS:
            inactive = True
            status = "HAREKETSIZ"

        self.still_for = still_for
        return status, fall, inactive

    def can_alert_fall(self):
        if time.time() - self.last_fall_alert >= cfg.ALERT_COOLDOWN_SECONDS:
            self.last_fall_alert = time.time()
            return True
        return False

    def can_alert_inact(self):
        if time.time() - self.last_inact_alert >= cfg.ALERT_COOLDOWN_SECONDS:
            self.last_inact_alert = time.time()
            self.last_move_time = time.time()   # uyaridan sonra sayaci sifirla
            return True
        return False

def send_alert(frame, title, body):
    print("[UYARI]", title, "-", body)
    # olay karesini diske kaydet (yedek kayit)
    if getattr(cfg, "SAVE_SNAPSHOT", False):
        d = "/home/demirci/snapshots"
        if not os.path.isdir(d):
            os.makedirs(d)
        cv2.imwrite("%s/olay_%d.jpg" % (d, int(time.time())), frame)
    # olay anini Telegram'a FOTO olarak gonder
    caption = "%s\n%s" % (title, body)
    if getattr(cfg, "SEND_PHOTO", True):
        ok, buf = cv2.imencode(".jpg", frame)
        if ok and tg.send_photo(buf.tobytes(), caption=caption):
            return
    tg.send_message(caption)   # foto basarisizsa en azindan metin gitsin

def main():
    net = cv2.dnn.readNetFromCaffe(PROTO, WEIGHTS)
    cap = cv2.VideoCapture(pipeline(), cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("HATA: kamera acilamadi"); return

    # EKRANSIZ (headless) mod: ekran/monitor yokken (odaya takili kart) pencere acma.
    headless = (os.environ.get("MONITOR_HEADLESS", "0") == "1"
                or not os.environ.get("DISPLAY"))

    mon = Monitor(cfg.CAM_HEIGHT)

    # ---- canli yayin (tarayicidan izleme) ----
    # Kamera zaten yukarida acildi; yayin sadece cizilmis kareyi gosterir.
    stream.start(cfg)

    tg.send_message("Yasli bakim izleme sistemi BASLADI. (%dsn hareketsizlik esigi)"
                    % cfg.INACTIVITY_SECONDS)
    print("Izleme basladi." + ("" if headless else " Pencerede 'q' ile cikis."))

    prev = time.time(); fps = 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            print("kare okunamadi"); break

        boxes = detect_people(net, frame)
        n = len(boxes)
        target = biggest(boxes)

        # yalnizca tek kisi varken izle (bakici varsa alarmlari durdur)
        monitoring = (not cfg.ONLY_WHEN_ALONE) or (n <= 1)

        status, fall, inactive = mon.update(target if monitoring else None,
                                            cfg.CAM_WIDTH, cfg.CAM_HEIGHT)

        # ---- ciz ----
        for (x1, y1, x2, y2, conf) in boxes:
            color = (0, 255, 0)
            if target and (x1, y1, x2, y2) == target[:4]:
                color = (0, 165, 255)   # takip edilen kisi turuncu
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        # ---- uyarilar ----
        if monitoring and fall and mon.can_alert_fall():
            send_alert(frame, "DUSME ALGILANDI!",
                       "Kisi yere dusmus olabilir, lutfen kontrol edin.")
        if monitoring and inactive and mon.can_alert_inact():
            saat = cfg.INACTIVITY_SECONDS / 3600.0
            send_alert(frame, "UZUN SURE HAREKETSIZ!",
                       "Kisi yaklasik %.1f saattir hareket etmiyor." % saat)

        # ---- ekran ustu bilgi ----
        now = time.time()
        fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev, 1e-3)); prev = now
        bar = "Kisi:%d  Durum:%s  %.1fFPS" % (n, status, fps)
        if not monitoring:
            bar += "  [coklu kisi - alarm durduruldu]"
        col = (0, 0, 255) if status in ("DUSME!", "HAREKETSIZ") else (0, 255, 0)
        cv2.putText(frame, bar, (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, col, 2)

        # ---- cizilmis kareyi canli yayina gonder ----
        stream.update_frame(frame)

        if headless:
            continue   # ekran yok: sadece izle, pencere acma
        cv2.imshow("Yasli Bakim Izleme", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release(); cv2.destroyAllWindows()
    tg.send_message("Izleme sistemi durduruldu.")

if __name__ == "__main__":
    main()
