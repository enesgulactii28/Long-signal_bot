"""
Ana tarama dongusu.
Calistirmak icin: python main.py
"""
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

import config
import data_fetcher as df_fetch
import signal_engine
import chart as chart_mod
import telegram_notify
import state


def process_symbol(exchange, symbol: str):
    if not state.can_send_signal(symbol):
        return

    df_5m = df_fetch.fetch_ohlcv_df(exchange, symbol, config.ENTRY_TIMEFRAME, config.CANDLES_LIMIT_5M)
    df_15m = df_fetch.fetch_ohlcv_df(exchange, symbol, config.CONFIRM_TIMEFRAME, config.CANDLES_LIMIT_15M)

    if df_5m is None or df_15m is None:
        return
    if len(df_5m) < config.MA_SLOW_LEN + 5 or len(df_15m) < config.FIB_SWING_LOOKBACK + 5:
        return

    result = signal_engine.evaluate_symbol(symbol, df_5m, df_15m)

    if not result.triggered:
        return

    print(f"[SİNYAL] {symbol} -> {result.checks}")

    chart_path = chart_mod.plot_signal_chart(
        symbol, result.df_5m, result.entry, result.stop, result.tp1, result.tp2, result.tp3
    )

    sent = telegram_notify.send_signal(
        symbol, chart_path, result.entry, result.stop, result.tp1, result.tp2, result.tp3,
        entry_time=result.df_5m.index[-1],
    )

    if sent:
        state.mark_signal_sent(symbol)
        print(f"[OK] {symbol} sinyali Telegram'a gönderildi.")


def run_scan_cycle(exchange, symbols: list):
    with ThreadPoolExecutor(max_workers=config.MAX_CONCURRENT_SYMBOLS) as executor:
        futures = {executor.submit(process_symbol, exchange, s): s for s in symbols}
        for future in as_completed(futures):
            symbol = futures[future]
            try:
                future.result()
            except Exception as e:
                print(f"[HATA] {symbol} işlenirken hata: {e}")
                traceback.print_exc()


def main():
    exchange = df_fetch.get_exchange()
    symbols = df_fetch.get_symbol_list(exchange)
    print(f"Taranacak coin sayısı: {len(symbols)}")

    while True:
        cycle_start = time.time()
        try:
            run_scan_cycle(exchange, symbols)
        except Exception as e:
            print(f"[HATA] Tarama döngüsünde hata: {e}")
            traceback.print_exc()

        elapsed = time.time() - cycle_start
        sleep_time = max(1, config.SCAN_INTERVAL_SECONDS - elapsed)
        print(f"Döngü tamamlandı ({elapsed:.1f}sn). {sleep_time:.0f} saniye sonra tekrar taranacak...")
        time.sleep(sleep_time)


if __name__ == "__main__":
    main()
