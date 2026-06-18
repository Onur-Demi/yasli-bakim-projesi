#!/usr/bin/env python3
# IMX219 (Jetson Nano) - INSAN TANIMA
# MobileNet-SSD (Caffe) DNN ile "person" sinifi tespiti + 180 derece dondurme
import cv2
import numpy as np
import time

MODEL_DIR = "/home/demirci/models"
PROTO = MODEL_DIR + "/MobileNetSSD_deploy.prototxt"
WEIGHTS = MODEL_DIR + "/MobileNetSSD_deploy.caffemodel"

CONF_THRESH = 0.45   # bu guvenden dusuk tespitleri yoksay
PERSON_CLASS = 15    # MobileNet-SSD VOC sinif indeksi: person

# nvarguscamerasrc -> ISP -> 180 derece dondurme -> BGR -> OpenCV
PIPELINE = (
    "nvarguscamerasrc sensor-id=0 ! "
    "video/x-raw(memory:NVMM),width=1280,height=720,framerate=30/1 ! "
    "nvvidconv flip-method=2 ! "
    "video/x-raw,format=BGRx ! videoconvert ! "
    "video/x-raw,format=BGR ! appsink drop=1 max-buffers=1"
)

def main():
    net = cv2.dnn.readNetFromCaffe(PROTO, WEIGHTS)
    cap = cv2.VideoCapture(PIPELINE, cv2.CAP_GSTREAMER)
    if not cap.isOpened():
        print("HATA: kamera acilamadi")
        return

    print("Insan tanima basladi. Pencerede 'q' ile cikis.")
    prev = time.time()
    fps = 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            print("kare okunamadi")
            break

        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300),
                                     127.5, swapRB=False)
        net.setInput(blob)
        detections = net.forward()

        count = 0
        for i in range(detections.shape[2]):
            conf = detections[0, 0, i, 2]
            cls = int(detections[0, 0, i, 1])
            if cls != PERSON_CLASS or conf < CONF_THRESH:
                continue
            count += 1
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (x1, y1, x2, y2) = box.astype("int")
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = "INSAN %.0f%%" % (conf * 100)
            cv2.putText(frame, label, (x1, max(y1 - 8, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # fps (yumusatilmis)
        now = time.time()
        fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev, 1e-3))
        prev = now

        cv2.putText(frame, "Kisi: %d  |  %.1f FPS" % (count, fps),
                    (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow("IMX219 - Insan Tanima", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
