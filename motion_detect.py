#!/usr/bin/env python3
# IMX219 (Jetson Nano) basit hareket algilama
# Kare farki (frame differencing) yontemi + 180 derece dondurme
import cv2
import numpy as np

# nvarguscamerasrc -> ISP -> 180 derece dondurme -> BGR -> OpenCV appsink
PIPELINE = (
    "nvarguscamerasrc sensor-id=0 ! "
    "video/x-raw(memory:NVMM),width=1280,height=720,framerate=30/1 ! "
    "nvvidconv flip-method=2 ! "
    "video/x-raw,format=BGRx ! videoconvert ! "
    "video/x-raw,format=BGR ! appsink drop=1 max-buffers=1"
)

MIN_AREA = 1500   # bu degerden kucuk hareketleri yoksay (gurultu filtresi)

def main():
    cap = cv2.VideoCapture(PIPELINE, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("HATA: kamera acilamadi")
        return

    avg = None  # calisan ortalama arka plan
    print("Hareket algilama basladi. Pencerede 'q' ile cikis.")

    while True:
        ok, frame = cap.read()
        if not ok:
            print("kare okunamadi")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)

        if avg is None:
            avg = gray.astype("float")
            continue

        # arka plani yavasca guncelle, anlik kare ile farkini al
        cv2.accumulateWeighted(gray, avg, 0.5)
        delta = cv2.absdiff(gray, cv2.convertScaleAbs(avg))

        thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL,
                                       cv2.CHAIN_APPROX_SIMPLE)

        motion = False
        for c in contours:
            if cv2.contourArea(c) < MIN_AREA:
                continue
            motion = True
            (x, y, w, h) = cv2.boundingRect(c)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        if motion:
            cv2.putText(frame, "HAREKET ALGILANDI", (15, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

        cv2.imshow("IMX219 - Hareket Algilama", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
