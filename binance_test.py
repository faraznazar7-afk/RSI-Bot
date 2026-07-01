import ccxt

exchange = ccxt.binance({
    'options': {
        'defaultType': 'future'
    }
})

markets = exchange.load_markets()

symbols = []

for market in markets:
    if markets[market]['quote'] == 'USDT' and markets[market]['active']:
        symbols.append(market)

print("Total USDT Futures:", len(symbols))
print(symbols[:20])  # show first 20