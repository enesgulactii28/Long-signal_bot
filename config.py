"""
Tüm ayarlar burada. Değerleri kendi stratejine göre değiştirebilirsin.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ---------------- TELEGRAM ----------------
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# ---------------- BORSA ----------------
EXCHANGE_ID = "binance"          # ccxt exchange id (binance, bybit, kucoin ...)
MARKET_TYPE = "future"           # "spot" ya da "future"
QUOTE_CURRENCY = "USDT"          # taranacak coinlerin karşı para birimi

# Taranacak coin listesi. Boş bırakırsan (None) borsadaki tüm USDT paritelerini otomatik tarar.
SYMBOL_WHITELIST = None
# Örnek: SYMBOL_WHITELIST = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]

# Bu coinler taranmayacak (stablecoin çiftleri vs.)
SYMBOL_BLACKLIST = ["USDC/USDT", "FDUSD/USDT", "TUSD/USDT", "DAI/USDT", "EUR/USDT"]

# ---------------- ZAMAN DİLİMLERİ ----------------
ENTRY_TIMEFRAME = "5m"
CONFIRM_TIMEFRAME = "15m"

CANDLES_LIMIT_5M = 300
CANDLES_LIMIT_15M = 200

# ---------------- MA (Hareketli Ortalama) Kesişimi ----------------
MA_FAST_LEN = 50
MA_SLOW_LEN = 100
MA_TYPE = "sma"          # "sma" veya "ema"

# ---------------- HACİM (Yüklü Alım) ----------------
VOLUME_LOOKBACK = 20          # ortalama hacim hesaplanırken bakılacak mum sayısı (son mum hariç)
VOLUME_SPIKE_MULTIPLIER = 8   # ortalama hacmin kaç katı
VOLUME_SPIKE_MIN_USD = 1_000_000  # ya da tek mumda minimum USD hacim

# ---------------- RSI ----------------
RSI_LEN = 14
RSI_MIN = 22
RSI_MAX = 75

# ---------------- SUPERTREND ----------------
SUPERTREND_ATR_LEN = 10
SUPERTREND_MULTIPLIER = 3.0
SUPERTREND_FLIP_LOOKBACK = 3   # son kaç mum içinde AL sinyaline dönmüş olmalı

# ---------------- MAVİLİMW (Kıvanç Özbilgiç) ----------------
# Not: Bu, TradingView'daki MavilimW indikatörünün genel kabul görmüş (Fibonacci
# serisiyle kademeli WMA) açık kaynak formülüdür. Piksel piksel aynı sonucu
# almak istersen orijinal Pine Script kodunu benimle paylaşman en sağlıklısı.
MAVILIMW_FMIN = 3
MAVILIMW_FMAX = 5
MAVILIMW_FLIP_LOOKBACK = 3      # son kaç mum içinde kırmızıdan maviye dönmüş olmalı

# ---------------- FIBONACCI (TP2 / TP3) ----------------
FIB_SWING_LOOKBACK = 60          # 15 dakikalıkta swing high/low aranacak mum sayısı
FIB_EXTENSION_LEVELS = [1.272, 1.618, 2.0]  # TP adayı olacak fib extension seviyeleri

# ---------------- RİSK YÖNETİMİ ----------------
STOP_LOSS_PCT = 0.03    # %3
TP1_PCT = 0.05          # %5

# ---------------- TARAMA DÖNGÜSÜ ----------------
SCAN_INTERVAL_SECONDS = 60      # kaç saniyede bir tarama yapılacak
SIGNAL_COOLDOWN_MINUTES = 60    # aynı coin için tekrar sinyal atmadan önce beklenecek süre
MAX_CONCURRENT_SYMBOLS = 8      # aynı anda kaç coin paralel taransın

# ---------------- DOSYA YOLLARI ----------------
STATE_FILE = "signal_state.json"
CHART_OUTPUT_DIR = "charts"
