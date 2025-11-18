from exchanges import coinbase, binance, kraken, bybit
from config import EXCHANGE_PAIRS, SUPPORTED_COINS

def fetch_all_prices():
    """
    Fetch prices from all exchanges for all supported coins
    :return: Dictionary with prices organized by exchange and coin
    """
    prices = {}
    
    exchanges = {
        'coinbase': coinbase,
        'binance': binance,
        'kraken': kraken,
        'bybit': bybit
    }
    
    for exchange_name, exchange_module in exchanges.items():
        prices[exchange_name] = {}
        for coin in SUPPORTED_COINS:
            symbol = EXCHANGE_PAIRS[exchange_name][coin]
            try:
                price = exchange_module.get_price(symbol)
                if price is not None:
                    prices[exchange_name][coin] = price
                else:
                    print(f"Failed to get price for {coin} on {exchange_name}")
            except Exception as e:
                print(f"Error fetching {coin} price from {exchange_name}: {str(e)}")
                prices[exchange_name][coin] = None
    
    return prices

def get_single_price(exchange_name, coin):
    """
    Get price for a specific coin on a specific exchange
    :param exchange_name: Name of the exchange
    :param coin: Coin symbol (BTC/XRP)
    :return: Price as float or None
    """
    exchanges = {
        'coinbase': coinbase,
        'binance': binance,
        'kraken': kraken,
        'bybit': bybit
    }
    
    if exchange_name not in exchanges:
        return None
    
    symbol = EXCHANGE_PAIRS[exchange_name][coin]
    try:
        return exchanges[exchange_name].get_price(symbol)
    except Exception as e:
        print(f"Error getting price for {coin} on {exchange_name}: {str(e)}")
        return None