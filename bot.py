import os
import requests
import time

TOKEN = os.environ["TELEGRAM_TOKEN"]
BASE = f"https://api.telegram.org/bot{TOKEN}"

def get_updates(offset=None):
    response = requests.get(
        BASE + "/getUpdates",
        params={"timeout": 10, "offset": offset},
        timeout=15
    )
    response.raise_for_status()
    return response.json()

def send_message(chat_id, text):
    requests.post(
        BASE + "/sendMessage",
        json={"chat_id": chat_id, "text": text},
        timeout=15
    ).raise_for_status()

def main():
    offset = None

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
                    "Telegram bağlantısı başarılı.\n"
                    "Oran alarm sistemi hazırlanıyor."
                )

        if offset is not None:
            get_updates(offset)

    except Exception as e:
        print("Hata:", e)

if __name__ == "__main__":
    main()
