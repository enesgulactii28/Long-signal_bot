"""
Teknik gösterge hesaplamaları.
Girdi: pandas DataFrame, kolonlar -> ['open','high','low','close','volume'], index=zaman
"""
import numpy as np
import pandas as pd


# ============================================================
# MOVING AVERAGE
# ============================================================
def add_moving_averages(df: pd.DataFrame, fast_len: int, slow_len: int, ma_type: str = "sma") -> pd.DataFrame:
    df = df.copy()
    if ma_type == "ema":
        df["ma_fast"] = df["close"].ewm(span=fast_len, adjust=False).mean()
        df["ma_slow"] = df["close"].ewm(span=slow_len, adjust=False).mean()
    else:
        df["ma_fast"] = df["close"].rolling(fast_len).mean()
        df["ma_slow"] = df["close"].rolling(slow_len).mean()
    return df


def ma_bullish_cross(df: pd.DataFrame, cross_lookback: int = 10) -> bool:
    """
    Sart 1: MA_fast (MA50) su anda MA_slow'un (MA100) USTUNDE.
    Sart 2: Bu kesisim yakin zamanda (son `cross_lookback` mum icinde) gerceklesmis,
            yani MA50 daha once MA100'un altindaydi. Boylece MA50>MA100 iken sonsuza
            kadar sinyal uretmeyi engelliyoruz.
    """
    if len(df) < cross_lookback + 1:
        return False
    window = df.iloc[-(cross_lookback + 1):]
    if window["ma_fast"].isna().any() or window["ma_slow"].isna().any():
        return False
    currently_above = window["ma_fast"].iloc[-1] > window["ma_slow"].iloc[-1]
    if not currently_above:
        return False
    was_below_before = (window["ma_fast"].iloc[:-1] <= window["ma_slow"].iloc[:-1]).any()
    return bool(was_below_before)


# ============================================================
# HACİM (YÜKLÜ ALIM)
# ============================================================
def volume_spike(df: pd.DataFrame, lookback: int, multiplier: float, min_usd: float) -> bool:
    if len(df) < lookback + 1:
        return False
    last = df.iloc[-1]
    avg_vol = df["volume"].iloc[-(lookback + 1):-1].mean()
    quote_vol_last = last["close"] * last["volume"]
    condition_multiplier = avg_vol > 0 and last["volume"] >= avg_vol * multiplier
    condition_usd = quote_vol_last >= min_usd
    return bool(condition_multiplier or condition_usd)


# ============================================================
# RSI
# ============================================================
def add_rsi(df: pd.DataFrame, length: int = 14) -> pd.DataFrame:
    df = df.copy()
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / length, min_periods=length, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / length, min_periods=length, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    df["rsi"] = 100 - (100 / (1 + rs))
    df["rsi"] = df["rsi"].fillna(50)
    return df


def rsi_in_range(df: pd.DataFrame, rsi_min: float, rsi_max: float) -> bool:
    if "rsi" not in df.columns or df["rsi"].isna().iloc[-1]:
        return False
    return rsi_min <= df["rsi"].iloc[-1] <= rsi_max


# ============================================================
# SUPERTREND
# ============================================================
def add_supertrend(df: pd.DataFrame, atr_len: int = 10, multiplier: float = 3.0) -> pd.DataFrame:
    df = df.copy()
    high, low, close = df["high"], df["low"], df["close"]

    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / atr_len, min_periods=atr_len, adjust=False).mean()

    hl2 = (high + low) / 2
    upperband = hl2 + multiplier * atr
    lowerband = hl2 - multiplier * atr

    final_upper = upperband.copy()
    final_lower = lowerband.copy()
    trend = pd.Series(index=df.index, dtype="int64")
    trend.iloc[0] = 1

    for i in range(1, len(df)):
        if close.iloc[i - 1] > final_upper.iloc[i - 1]:
            final_upper.iloc[i] = max(upperband.iloc[i], final_upper.iloc[i - 1]) if close.iloc[i] > final_upper.iloc[i - 1] else upperband.iloc[i]
        final_upper.iloc[i] = upperband.iloc[i] if (upperband.iloc[i] < final_upper.iloc[i - 1] or close.iloc[i - 1] > final_upper.iloc[i - 1]) else final_upper.iloc[i - 1]
        final_lower.iloc[i] = lowerband.iloc[i] if (lowerband.iloc[i] > final_lower.iloc[i - 1] or close.iloc[i - 1] < final_lower.iloc[i - 1]) else final_lower.iloc[i - 1]

        if trend.iloc[i - 1] == 1:
            trend.iloc[i] = -1 if close.iloc[i] < final_lower.iloc[i] else 1
        else:
            trend.iloc[i] = 1 if close.iloc[i] > final_upper.iloc[i] else -1

    st_line = np.where(trend == 1, final_lower, final_upper)
    df["supertrend"] = st_line
    df["supertrend_dir"] = trend  # 1 = yükseliş (AL), -1 = düşüş (SAT)
    return df


def supertrend_bullish_flip(df: pd.DataFrame, lookback: int = 3) -> bool:
    """SuperTrend, son `lookback` mum icinde SAT'tan AL yonune donmus mu?"""
    if "supertrend_dir" not in df.columns or len(df) < lookback + 1:
        return False
    recent = df["supertrend_dir"].iloc[-(lookback + 1):]
    if recent.iloc[-1] != 1:
        return False
    return bool((recent.iloc[:-1] == -1).any())


def supertrend_is_bullish(df: pd.DataFrame) -> bool:
    return "supertrend_dir" in df.columns and df["supertrend_dir"].iloc[-1] == 1


# ============================================================
# MAVİLİMW  (Kıvanç Özbilgiç - açık kaynak Fibonacci WMA kademesi)
# ============================================================
def _wma(series: pd.Series, length: int) -> pd.Series:
    weights = np.arange(1, length + 1)
    return series.rolling(length).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)


def add_mavilimw(df: pd.DataFrame, fmin: int = 3, fmax: int = 5) -> pd.DataFrame:
    df = df.copy()
    # Fibonacci serisi türetimi: F1=fmin, F2=fmax, F3=F1+F2, F4=F2+F3, F5=F3+F4, F6=F4+F5
    f1, f2 = fmin, fmax
    f3, f4, f5, f6 = f1 + f2, f2 + (f1 + f2), (f1 + f2) + (f2 + f1 + f2), 0
    f3 = f1 + f2
    f4 = f2 + f3
    f5 = f3 + f4
    f6 = f4 + f5

    m1 = _wma(df["close"], f1)
    m2 = _wma(m1, f2)
    m3 = _wma(m2, f3)
    m4 = _wma(m3, f4)
    m5 = _wma(m4, f5)
    mavw = _wma(m5, f6)

    df["mavilimw"] = mavw
    df["mavilimw_trend"] = np.where(mavw.diff() >= 0, 1, -1)  # 1=mavi(yukarı), -1=kırmızı(aşağı)
    return df


def mavilimw_bullish_flip(df: pd.DataFrame, lookback: int = 3) -> bool:
    if "mavilimw_trend" not in df.columns or len(df) < lookback + 2:
        return False
    recent = df["mavilimw_trend"].iloc[-(lookback + 1):]
    if recent.isna().any():
        return False
    if recent.iloc[-1] != 1:
        return False
    return (recent.iloc[:-1] == -1).any()


# ============================================================
# FVG (Fair Value Gap) - ICT üç mumluk boşluk yöntemi
# ============================================================
def find_bullish_fvg(df: pd.DataFrame, lookback: int = 15, must_be_unfilled: bool = True) -> dict | None:
    """
    Bullish FVG: mum[i-2].high < mum[i].low  (aradaki mum[i-1] güçlü yükseliş mumu)
    Gap aralığı: (mum[i-2].high, mum[i].low)
    """
    n = len(df)
    if n < 3:
        return None
    start = max(2, n - lookback)
    last_close = df["close"].iloc[-1]

    for i in range(n - 1, start - 1, -1):
        high_left = df["high"].iloc[i - 2]
        low_right = df["low"].iloc[i]
        if low_right > high_left:
            gap_low, gap_high = high_left, low_right
            if must_be_unfilled:
                # bu FVG'den sonraki mumlar boşluğu tamamen doldurmuş mu?
                candles_after = df.iloc[i + 1:]
                if len(candles_after) > 0 and (candles_after["low"] <= gap_low).any():
                    continue
            return {
                "index": df.index[i],
                "gap_low": float(gap_low),
                "gap_high": float(gap_high),
                "price_above_gap": bool(last_close >= gap_low),
            }
    return None


# ============================================================
# FIBONACCI (TP2 / TP3 için)
# ============================================================
def fibonacci_extension_targets(df: pd.DataFrame, lookback: int, ext_levels: list, entry_price: float) -> list:
    """
    15 dakikalık grafikte son `lookback` mumdaki en düşük (swing low) ve en yüksek
    (swing high) noktalar arasında fibonacci extension seviyeleri hesaplanır.
    entry_price'ın ÜZERİNDE kalan seviyeler TP adayı olarak döner (küçükten büyüğe sıralı).
    """
    window = df.iloc[-lookback:]
    swing_low = float(window["low"].min())
    swing_high = float(window["high"].max())
    diff = swing_high - swing_low
    if diff <= 0:
        return []

    targets = []
    for lvl in sorted(ext_levels):
        price = swing_low + diff * lvl
        if price > entry_price:
            targets.append(round(price, 8))
    return targets


def fibonacci_levels_full(df: pd.DataFrame, lookback: int) -> dict:
    """Grafiğe çizmek için tüm standart fib retracement/extension seviyeleri."""
    window = df.iloc[-lookback:]
    swing_low = float(window["low"].min())
    swing_high = float(window["high"].max())
    diff = swing_high - swing_low
    levels = {}
    for lvl in [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.272, 1.618, 2.0]:
        levels[lvl] = round(swing_low + diff * lvl, 8)
    return {"swing_low": swing_low, "swing_high": swing_high, "levels": levels}
