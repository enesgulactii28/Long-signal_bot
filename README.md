# Kripto LONG Sinyal Botu (Telegram)

Binance verisiyle coin tarayan, aşağıdaki tüm şartlar sağlandığında Telegram'a
grafikli LONG sinyali gönderen bot.

## Kontrol Ettiği Şartlar (hepsi AYNI ANDA sağlanmalı)

| # | Şart | Zaman Dilimi |
|---|------|-------------|
| 1 | MA50, MA100'ü yukarı kesmiş ve MA50 > MA100 | 5 dk |
| 2 | Hacim patlaması: son mum, ortalamanın 8 katı **veya** ≥ 1.000.000 USD | 5 dk |
| 3 | RSI(14) değeri 22–75 arasında | 5 dk |
| 4 | SuperTrend(10,3) yeni AL sinyaline dönmüş | 5 dk |
| 5 | MavilimW kırmızıdan maviye dönmüş (AL sinyali) | 5 dk |

Şartlar sağlanınca:
- **Stop:** giriş fiyatının %3 altı
- **TP1:** giriş fiyatının %5 üstü
- **TP2 / TP3:** 15 dakikalık grafikte son swing low-high aralığından hesaplanan
  Fibonacci extension seviyeleri (1.272 / 1.618 / 2.0)

Sinyal geldiğinde 5 dakikalık mum grafiği üstünde giriş/stop/TP çizgileriyle
birlikte Telegram'a PNG olarak gönderilir.

## ⚠️ Önemli Notlar (mutlaka oku)

1. **MavilimW formülü**: Kod, Kıvanç Özbilgiç'in TradingView'daki MavilimW
   indikatörünün genel bilinen açık-kaynak mantığını (Fibonacci sayılarıyla
   kademeli WMA) kullanıyor. TradingView'daki görselle **piksel piksel birebir**
   aynı sonucu istiyorsan, orijinal Pine Script kodunu bana iletirsen doğrudan
   o formüle göre uyarlarım.
2. **Fibonacci swing tespiti** basit/genel kabul görmüş kurallarla
   yapılıyor (son N mumda en düşük/en yüksek nokta). Kendi swing tanımın
   farklıysa (örn. pivot bazlı) `config.py`'de `FIB_SWING_LOOKBACK` değerini
   ayarlayabilir ya da bana farklı bir kural tarif edebilirsin.
3. **Bu bot yatırım tavsiyesi değildir.** Canlıya almadan önce mutlaka demo/
   testnet ortamında ve küçük miktarlarla test et. Piyasa koşulları, API
   gecikmeleri, kayma (slippage) gibi faktörler gerçek sonuçları etkiler.

## Kurulum

```bash
cd crypto-signal-bot
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` dosyasını doldur:
```
TELEGRAM_BOT_TOKEN=BotFather'dan aldığın token
TELEGRAM_CHAT_ID=mesajın gideceği chat/kanal id'si
```

**Telegram Bot Token nasıl alınır:**
1. Telegram'da [@BotFather](https://t.me/BotFather) ile konuş, `/newbot` yaz.
2. Verdiği token'ı `.env` dosyasına `TELEGRAM_BOT_TOKEN` olarak yapıştır.
3. Sinyallerin gideceği kanal/grubu oluştur, botu oraya ekle (kanaldaysa admin yap).
4. Chat ID'yi öğrenmek için: kanala bir mesaj at, sonra tarayıcıda
   `https://api.telegram.org/bot<TOKEN>/getUpdates` adresine git, `chat.id`
   değerini `.env`'e `TELEGRAM_CHAT_ID` olarak yapıştır (kanal/grup id'leri
   genelde `-100` ile başlar).

## Ayarları Değiştirme

Tüm eşik değerleri, zaman dilimleri, coin listesi vb. `config.py` içinde.
Örneğin sadece belirli coinleri taramak istersen:

```python
SYMBOL_WHITELIST = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
```

## Çalıştırma

```bash
python3 main.py
```

Bot, `config.SCAN_INTERVAL_SECONDS` (varsayılan 60 sn) aralıklarla tüm
USDT paritelerini tarar. Bir coin için sinyal atıldıktan sonra
`SIGNAL_COOLDOWN_MINUTES` (varsayılan 60 dk) süresince aynı coin için
tekrar sinyal atılmaz — bu, `signal_state.json` dosyasında tutulur.

## Sunucuda 7/24 Çalıştırma (opsiyonel)

VPS'te arka planda sürekli çalışması için `systemd` veya `tmux`/`screen`
kullanabilirsin. Örnek `systemd` servisi istersen ayrıca hazırlayabilirim.

## Proje Yapısı

```
config.py            -> tüm ayarlar
data_fetcher.py       -> ccxt ile borsadan veri çekme
indicators.py          -> MA, RSI, SuperTrend, MavilimW, Fibonacci
signal_engine.py        -> tüm şartları birleştirip sinyal üretme
chart.py                -> grafik çizimi (giriş/stop/TP çizgileriyle)
telegram_notify.py      -> Telegram'a gönderim
state.py                -> cooldown / tekrar sinyal engelleme
main.py                 -> ana tarama döngüsü
```
