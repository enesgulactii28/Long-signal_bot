"""
Ayni coin icin cooldown suresi dolmadan tekrar sinyal atilmasini engeller.
Basit JSON dosyasinda saklar (veritabani gerektirmez).
"""
import json
import os
from datetime import datetime, timedelta

import config


def _load() -> dict:
    if not os.path.exists(config.STATE_FILE):
        return {}
    try:
        with open(config.STATE_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def _save(state: dict):
    with open(config.STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def can_send_signal(symbol: str) -> bool:
    state = _load()
    last = state.get(symbol)
    if not last:
        return True
    last_time = datetime.fromisoformat(last)
    return datetime.utcnow() - last_time >= timedelta(minutes=config.SIGNAL_COOLDOWN_MINUTES)


def mark_signal_sent(symbol: str):
    state = _load()
    state[symbol] = datetime.utcnow().isoformat()
    _save(state)
