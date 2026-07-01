import ccxt
import pandas as pd

exchange = ccxt.binance({
    'options': {
        'defaultType': 'future'
    }
})

symbol = 'BTC/USDT:USDT'
timeframe = '15m'

# fetch last 100 candles
ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=100)

# convert to dataframe
df = pd.DataFrame(ohlcv, columns=[
    'timestamp', 'open', 'high', 'low', 'close', 'volume'
])

print(df.tail())
