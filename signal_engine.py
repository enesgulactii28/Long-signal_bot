"""
Tum kriterleri birlestirip nihai LONG sinyalini uretir.
"""
from dataclasses import dataclass, field

import pandas as pd

import config
import indicators as ind


@dataclass
class SignalResult:
    symbol: str
    triggered: bool
    entry: float = 0.0
    stop: float = 0.0
    tp1: float = 0.0
    tp2: float | None = None
    tp3: float | None = None
    df_5m: pd.DataFrame = None
    df_15m: pd.DataFrame = None
    fib_info: dict = field(default_factory=dict)
    checks: dict = field(default_factory=dict)   # her kriterin tek tek sonucu (loglama/debug icin)


def evaluate_symbol(symbol: str, df_5m: pd.DataFrame, df_15m: pd.DataFrame) -> SignalResult:
    checks = {}

    # --- 5 dakikalik gostergeleri hesapla ---
    df_5m = ind.add_moving_averages(df_5m, config.MA_FAST_LEN, config.MA_SLOW_LEN, config.MA_TYPE)
    df_5m = ind.add_rsi(df_5m, config.RSI_LEN)
    df_5m = ind.add_supertrend(df_5m, config.SUPERTREND_ATR_LEN, config.SUPERTREND_MULTIPLIER)
    df_5m = ind.add_mavilimw(df_5m, config.MAVILIMW_FMIN, config.MAVILIMW_FMAX)

    checks["ma50_kesisim"] = ind.ma_bullish_cross(df_5m)
    checks["hacim_patlamasi"] = ind.volume_spike(
        df_5m, config.VOLUME_LOOKBACK, config.VOLUME_SPIKE_MULTIPLIER, config.VOLUME_SPIKE_MIN_USD
    )
    checks["rsi_araliginda"] = ind.rsi_in_range(df_5m, config.RSI_MIN, config.RSI_MAX)
    checks["supertrend_al"] = ind.supertrend_bullish_flip(df_5m, config.SUPERTREND_FLIP_LOOKBACK)
    checks["mavilimw_al"] = ind.mavilimw_bullish_flip(df_5m, config.MAVILIMW_FLIP_LOOKBACK)

    all_ok = all(checks.values())

    if not all_ok:
        return SignalResult(symbol=symbol, triggered=False, df_5m=df_5m, df_15m=df_15m, checks=checks)

    entry = float(df_5m["close"].iloc[-1])
    stop = round(entry * (1 - config.STOP_LOSS_PCT), 8)
    tp1 = round(entry * (1 + config.TP1_PCT), 8)

    fib_targets = ind.fibonacci_extension_targets(
        df_15m, config.FIB_SWING_LOOKBACK, config.FIB_EXTENSION_LEVELS, entry_price=tp1
    )
    tp2 = fib_targets[0] if len(fib_targets) >= 1 else round(tp1 * 1.05, 8)
    tp3 = fib_targets[1] if len(fib_targets) >= 2 else round(tp2 * 1.05, 8)

    fib_info = ind.fibonacci_levels_full(df_15m, config.FIB_SWING_LOOKBACK)

    return SignalResult(
        symbol=symbol,
        triggered=True,
        entry=entry,
        stop=stop,
        tp1=tp1,
        tp2=tp2,
        tp3=tp3,
        df_5m=df_5m,
        df_15m=df_15m,
        fib_info=fib_info,
        checks=checks,
    )
