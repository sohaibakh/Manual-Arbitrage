from exchanges import coinbase, binance, kraken, bybit
from config import EXCHANGE_PAIRS

def execute_arbitrage(coin, buy_exchange, sell_exchange, amount):
    """
    Execute arbitrage trade by placing buy and sell orders
    :param coin: Coin to trade (BTC/XRP)
    :param buy_exchange: Exchange to buy from
    :param sell_exchange: Exchange to sell to
    :param amount: Amount to trade
    :return: Trade result dictionary
    """
    result = {
        'success': False,
        'buy_result': None,
        'sell_result': None,
        'error': None
    }
    
    try:
        # Get the appropriate exchange modules
        exchanges = {
            'coinbase': coinbase,
            'binance': binance,
            'kraken': kraken,
            'bybit': bybit
        }
        
        if buy_exchange not in exchanges or sell_exchange not in exchanges:
            result['error'] = f"Unsupported exchange: {buy_exchange} or {sell_exchange}"
            return result
        
        buy_module = exchanges[buy_exchange]
        sell_module = exchanges[sell_exchange]
        
        # Get the trading symbols
        symbol_buy = EXCHANGE_PAIRS[buy_exchange][coin]
        symbol_sell = EXCHANGE_PAIRS[sell_exchange][coin]
        
        # Place buy order
        buy_result = buy_module.place_order(symbol_buy, 'buy' if buy_exchange == 'coinbase' else 'BUY', amount)
        result['buy_result'] = buy_result
        
        if buy_result is None:
            result['error'] = f"Failed to place buy order on {buy_exchange}"
            return result
        
        # Place sell order
        sell_result = sell_module.place_order(symbol_sell, 'sell' if sell_exchange == 'coinbase' else 'Sell', amount)
        result['sell_result'] = sell_result
        
        if sell_result is None:
            result['error'] = f"Failed to place sell order on {sell_exchange}"
            return result
        
        # If both orders succeeded
        result['success'] = True
        print(f"Arbitrage executed: Buy {amount} {coin} on {buy_exchange}, Sell {amount} {coin} on {sell_exchange}")
        
    except Exception as e:
        result['error'] = f"Error executing arbitrage: {str(e)}"
        print(result['error'])
    
    return result