import ccxt
import pandas as pd
import numpy as np
import time
import requests
from datetime import datetime, timezone

# ================= TELEGRAM =================
TOKEN = "8614024292:AAFB07KkSpH8Z1aaXxKI7di7WLMCw6lBdv0"
CHAT_ID = "6034215535"

def send_message(text):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": text})
    except Exception as e:
        print("Telegram error:", e)

send_message("✅ RSI Bot Started")

# ================= BINANCE =================
exchange = ccxt.binance({
    'options': {'defaultType': 'future'},
    'enableRateLimit': True
})

timeframe = '15m'
period = 6

markets = exchange.load_markets()

symbols = [
    s for s in markets
    if markets[s]['quote'] == 'USDT'
    and markets[s]['active']
    and '/USDT:USDT' in s
]

print(f"Loaded {len(symbols)} symbols")

# ================= STATE =================
last_processed_candle = {}
alert_state = {}

# ================= RSI =================
def calculate_rsi(df, period=6):
    delta = df['close'].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1/period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, adjust=False).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

# ================= MAIN SCAN =================
def run_scan():

    for symbol in symbols:

        try:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=100)

            df = pd.DataFrame(ohlcv, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume'
            ])

            df = df.iloc[:-1].copy()  # remove live candle

            candle_time = df['timestamp'].iloc[-1]

            # prevent duplicate candle processing
            if symbol in last_processed_candle:
                if last_processed_candle[symbol] == candle_time:
                    continue

            last_processed_candle[symbol] = candle_time

            # RSI
            rsi = calculate_rsi(df)

            last_close = float(df['close'].iloc[-1])

            # init state
            if symbol not in alert_state:
                alert_state[symbol] = False

            # ================= 3-CANDLE ALERT (ONLY CHANGE) =================
            if (
                rsi.iloc[-1] >= 85 and
                rsi.iloc[-2] >= 85 and
                rsi.iloc[-3] >= 85 and
                not alert_state[symbol]
            ):

                msg = (
                    f"🔥 RSI ALERT\n"
                    f"{symbol}\n"
                    f"RSI: {rsi.iloc[-1]:.2f}\n"
                    f"Close: {last_close}\n"
                    f"Time: {datetime.now(timezone.utc)}"
                )

                send_message(msg)
                alert_state[symbol] = True

            # reset
            if rsi.iloc[-1] <= 83:
                alert_state[symbol] = False

        except Exception as e:
            print("Error:", symbol, e)

# ================= LOOP =================
while True:
    print("Scanning on candle close...")
    run_scan()
    time.sleep(10)