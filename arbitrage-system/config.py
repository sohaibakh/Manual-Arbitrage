import os
from dotenv import load_dotenv

load_dotenv()

# Exchange API keys
COINBASE_API_KEY = os.getenv('COINBASE_API_KEY')
COINBASE_SECRET_KEY = os.getenv('COINBASE_SECRET_KEY')
COINBASE_PASSPHRASE = os.getenv('COINBASE_PASSPHRASE')

BINANCE_API_KEY = os.getenv('BINANCE_API_KEY')
BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY')

KRAKEN_API_KEY = os.getenv('KRAKEN_API_KEY')
KRAKEN_SECRET_KEY = os.getenv('KRAKEN_SECRET_KEY')

BYBIT_API_KEY = os.getenv('BYBIT_API_KEY')
BYBIT_SECRET_KEY = os.getenv('BYBIT_SECRET_KEY')

# Arbitrage settings
SPREAD_THRESHOLD = float(os.getenv('SPREAD_THRESHOLD', 1.0))  # in percentage

# Supported coins
SUPPORTED_COINS = ['BTC', 'XRP']

# Exchange pairs mapping
EXCHANGE_PAIRS = {
    'coinbase': {
        'BTC': 'BTC-USDT',
        'XRP': 'XRP-USDT'
    },
    'binance': {
        'BTC': 'BTCUSDT',
        'XRP': 'XRPUSDT'
    },
    'kraken': {
        'BTC': 'BTCUSDT',
        'XRP': 'XRPUSDT'
    },
    'bybit': {
        'BTC': 'BTCUSDT',
        'XRP': 'XRPUSDT'
    }
}