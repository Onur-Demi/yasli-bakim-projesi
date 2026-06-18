#!/bin/bash
# Yasli bakim izleme sistemini baslatir.
# Masaustundeki kisayol bu dosyayi calistirir.
export DISPLAY=:0
cd /home/demirci
echo "============================================"
echo " YASLI BAKIM IZLEME SISTEMI"
echo " Kapatmak icin: kamera penceresinde 'q' tusu"
echo "============================================"
python3 /home/demirci/elderly_monitor.py
echo ""
echo "Sistem durdu. Kapatmak icin bu pencerede Enter'a bas."
read
