import ccxt
import pandas as pd
import numpy as np

exchange = ccxt.binance({
    'options': {
        'defaultType': 'future'
    }
})

symbol = 'BTC/USDT:USDT'
timeframe = '15m'

ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=100)

df = pd.DataFrame(ohlcv, columns=[
    'timestamp', 'open', 'high', 'low', 'close', 'volume'
])

# RSI CALCULATION (simple version)
period = 6

delta = df['close'].diff()

gain = np.where(delta > 0, delta, 0)
loss = np.where(delta < 0, -delta, 0)

avg_gain = pd.Series(gain).rolling(window=period).mean()
avg_loss = pd.Series(loss).rolling(window=period).mean()

rs = avg_gain / avg_loss
rsi = 100 - (100 / (1 + rs))

df['rsi'] = rsi

print(df[['close', 'rsi']].tail(20))
