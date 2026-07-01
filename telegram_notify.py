"""
Telegram Bot API ile grafik + sinyal metnini gonderir.
"""
import requests

import config


def format_signal_message(symbol: str, entry: float, stop: float, tp1: float,
                            tp2: float, tp3: float, entry_time) -> str:
    clean_symbol = symbol.replace("/", "")
    return (
        f"🟢 *LONG SİNYALİ*\n\n"
        f"*Coin:* `{clean_symbol}`\n"
        f"*Yön:* LONG\n"
        f"*Zaman Dilimi:* 5 dk\n\n"
        f"*Giriş:* `{entry:.6g}`  ({entry_time.strftime('%H:%M')})\n"
        f"*Stop:* `{stop:.6g}`  (-%3)\n"
        f"*TP1:* `{tp1:.6g}`  (+%5)\n"
        f"*TP2:* `{tp2:.6g}`  (Fibonacci)\n"
        f"*TP3:* `{tp3:.6g}`  (Fibonacci)\n"
    )


def send_signal(symbol: str, chart_path: str, entry: float, stop: float,
                 tp1: float, tp2: float, tp3: float, entry_time) -> bool:
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        print("[UYARI] TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID tanımlı değil, mesaj gönderilmedi.")
        return False

    caption = format_signal_message(symbol, entry, stop, tp1, tp2, tp3, entry_time)
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendPhoto"

    with open(chart_path, "rb") as photo:
        resp = requests.post(
            url,
            data={
                "chat_id": config.TELEGRAM_CHAT_ID,
                "caption": caption,
                "parse_mode": "Markdown",
            },
            files={"photo": photo},
            timeout=30,
        )

    if resp.status_code != 200:
        print(f"[HATA] Telegram gönderim hatası: {resp.status_code} {resp.text}")
        return False
    return True
