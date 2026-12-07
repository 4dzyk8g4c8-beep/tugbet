import os
import requests
import time

TOKEN = os.environ["TELEGRAM_TOKEN"]
BASE = f"https://api.telegram.org/bot{TOKEN}"

def get_updates(offset=None):
    return requests.get(
        BASE + "/getUpdates",
        params={"timeout": 25, "offset": offset},
        timeout=30
    ).json()

def send_message(chat_id, text):
    requests.post(
        BASE + "/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=20
    )

def main():
    offset = None
    send_message  # Telegram API fonksiyonunu hazırla

    while True:
        try:
            data = get_updates(offset)
            for update in data.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message", {})
                chat_id = message.get("chat", {}).get("id")
                text = message.get("text", "")

                if chat_id and text == "/start":
                    send_message(
                        chat_id,
                        "📡 Oran Radar Türkiye'ye hoş geldin!\n\n"
                        "Oran takip sistemi hazırlanıyor."
                    )
        except Exception as e:
            print("Hata:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
