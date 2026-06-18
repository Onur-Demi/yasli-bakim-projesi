# -*- coding: utf-8 -*-
# Bota Telegram'dan bir mesaj attiktan SONRA bunu calistir; CHAT_ID'yi gosterir.
import requests
import monitor_config as cfg

if "BURAYA" in str(cfg.TELEGRAM_BOT_TOKEN):
    print("Once monitor_config.py icine TELEGRAM_BOT_TOKEN yaz.")
    raise SystemExit

url = "https://api.telegram.org/bot%s/getUpdates" % cfg.TELEGRAM_BOT_TOKEN
r = requests.get(url, timeout=15).json()
if not r.get("ok"):
    print("Hata:", r)
elif not r.get("result"):
    print("Hic mesaj yok. Once Telegram'dan BOTUNA bir mesaj at, sonra tekrar calistir.")
else:
    for u in r["result"]:
        msg = u.get("message") or u.get("edited_message") or {}
        chat = msg.get("chat", {})
        if chat:
            print("CHAT_ID =", chat.get("id"),
                  "| isim:", chat.get("first_name"), chat.get("username"))
    print("\nYukaridaki CHAT_ID'yi monitor_config.py icine yaz.")
