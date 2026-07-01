"""
ccxt uzerinden borsadan mum verisi ve coin listesi cekme.
"""
import ccxt
import pandas as pd

import config


def get_exchange():
    exchange_class = getattr(ccxt, config.EXCHANGE_ID)
    exchange = exchange_class({
        "enableRateLimit": True,
        "options": {"defaultType": config.MARKET_TYPE},
    })
    return exchange


def get_symbol_list(exchange) -> list:
    if config.SYMBOL_WHITELIST:
        return config.SYMBOL_WHITELIST

    markets = exchange.load_markets()
    symbols = []
    for symbol, market in markets.items():
        if not market.get("active", True):
            continue
        if market.get("quote") != config.QUOTE_CURRENCY:
            continue
        if config.MARKET_TYPE == "future" and not market.get("swap", False) and not market.get("future", False):
            continue
        if config.MARKET_TYPE == "spot" and not market.get("spot", False):
            continue
        if symbol in config.SYMBOL_BLACKLIST:
            continue
        symbols.append(symbol)
    return sorted(set(symbols))


def fetch_ohlcv_df(exchange, symbol: str, timeframe: str, limit: int) -> pd.DataFrame | None:
    try:
        raw = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    except Exception as e:
        print(f"[HATA] {symbol} {timeframe} veri cekilemedi: {e}")
        return None

    if not raw or len(raw) < 10:
        return None

    df = pd.DataFrame(raw, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df.set_index("timestamp", inplace=True)
    return df
