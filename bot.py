import os
import json
import requests

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
PINNFEED_API_KEY = os.environ["PINNFEED_API_KEY"]

TG = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
PF = "https://pinnfeed.io/v1/drops"
STATE_FILE = "state.json"


def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"offset": 0, "chat_id": None, "sent": []}


def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)


def telegram(method, payload=None):
    r = requests.post(
        f"{TG}/{method}",
        json=payload or {},
        timeout=20
    )
    r.raise_for_status()
    return r.json()


def send_message(chat_id, text):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })


def get_updates(offset):
    r = requests.get(
        f"{TG}/getUpdates",
        params={"offset": offset, "timeout": 5},
        timeout=15
    )
    r.raise_for_status()
    return r.json().get("result", [])


def get_drops():
    r = requests.get(
        PF,
        headers={"x-api-key": PINNFEED_API_KEY},
        params={
            "sport": "soccer,basketball",
            "minutes": 15,
            "min_pct": 5,
            "limit": 100
        },
        timeout=25
    )
    r.raise_for_status()
    return r.json().get("drops", [])


def main():
    state = load_state()
    offset = state.get("offset", 0)
    chat_id = state.get("chat_id")

    # Telegram /start komutlarını işle
    updates = get_updates(offset)

    for update in updates:
        state["offset"] = update["update_id"] + 1

        msg = update.get("message", {})
        text = msg.get("text", "")
        cid = msg.get("chat", {}).get("id")

        if cid and text == "/start":
            chat_id = cid
            state["chat_id"] = cid
            send_message(
                cid,
                "📡 Oran Radar Türkiye aktif!\n"
                "Futbol ve basketbol oran düşüşlerini takip edeceğim."
            )

    if not chat_id:
        print("Telegram'da botuna /start gönder.")
        save_state(state)
        return

    drops = get_drops()
    sent = set(state.get("sent", []))

    for d in drops:
        key = "|".join(str(d.get(k, "")) for k in [
            "eventId", "marketId", "outcome", "from", "to", "movedAt"
        ])

        if key in sent:
            continue

        home = d.get("home") or "Ev sahibi"
        away = d.get("away") or "Deplasman"
        sport = d.get("sport", "Spor")
        outcome = d.get("outcome", "Seçim")
        old = d.get("from", "?")
        new = d.get("to", "?")
        pct = d.get("dropPct", 0)
        live = "Canlı" if d.get("live") else "Maç önü"

        message = (
            f"📉 ORAN DÜŞÜŞÜ\n\n"
            f"🏟 {home} - {away}\n"
            f"🏅 {sport} | {live}\n"
            f"🎯 {d.get('market', 'Market')} / {outcome}\n"
            f"⬇️ {old} → {new}\n"
            f"📊 Düşüş: %{pct}"
        )

        send_message(chat_id, message)
        sent.add(key)

    state["sent"] = list(sent)[-500:]
    save_state(state)
    print(f"Tarama tamamlandı. API düşüş sayısı: {len(drops)}")


if __name__ == "__main__":
    main()
