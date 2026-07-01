"""
5 dakikalik mum grafigini cizer; giris/stop/TP seviyelerini yatay cizgi olarak
ekler ve PNG olarak kaydeder. Ek bagimlilik gerektirmesin diye mplfinance yerine
saf matplotlib kullanildi.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle

import config


def plot_signal_chart(symbol: str, df_5m, entry: float, stop: float, tp1: float,
                       tp2: float, tp3: float, candles: int = 100) -> str:
    df = df_5m.tail(candles).copy()

    fig, ax = plt.subplots(figsize=(11, 6), facecolor="#0e1117")
    ax.set_facecolor("#0e1117")

    x = mdates.date2num(df.index.to_pydatetime())
    width = (x[1] - x[0]) * 0.6 if len(x) > 1 else 0.001

    for xi, (_, row) in zip(x, df.iterrows()):
        color = "#26a69a" if row["close"] >= row["open"] else "#ef5350"
        ax.plot([xi, xi], [row["low"], row["high"]], color=color, linewidth=0.8)
        rect = Rectangle(
            (xi - width / 2, min(row["open"], row["close"])),
            width,
            max(abs(row["close"] - row["open"]), 1e-9),
            facecolor=color, edgecolor=color,
        )
        ax.add_patch(rect)

    def hline(price, color, label, style="--"):
        ax.axhline(price, color=color, linestyle=style, linewidth=1.2, alpha=0.9)
        ax.text(x[-1], price, f"  {label}: {price:.6g}", color=color,
                 va="center", fontsize=9, fontweight="bold")

    hline(entry, "#ffffff", "GİRİŞ")
    hline(stop, "#ef5350", "STOP (-3%)")
    hline(tp1, "#26a69a", "TP1 (+5%)")
    hline(tp2, "#42a5f5", "TP2 (FIB)")
    hline(tp3, "#ab47bc", "TP3 (FIB)")

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.tick_params(colors="white")
    for spine in ax.spines.values():
        spine.set_color("#2a2e39")

    ax.set_title(f"{symbol} — 5 Dakikalık Grafik — LONG SİNYALİ", color="white", fontsize=13, fontweight="bold")
    ax.set_xlim(x[0] - width, x[-1] + width * 15)
    fig.autofmt_xdate()
    plt.tight_layout()

    import os
    os.makedirs(config.CHART_OUTPUT_DIR, exist_ok=True)
    safe_symbol = symbol.replace("/", "")
    path = os.path.join(config.CHART_OUTPUT_DIR, f"{safe_symbol}_{df.index[-1].strftime('%Y%m%d_%H%M')}.png")
    fig.savefig(path, dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path
