from config import SPREAD_THRESHOLD, SUPPORTED_COINS

def compare_prices(prices, spread_threshold=SPREAD_THRESHOLD):
    """
    Compare prices between all exchanges to find arbitrage opportunities
    :param prices: Dictionary with prices organized by exchange and coin
    :param spread_threshold: Minimum percentage difference to consider arbitrage
    :return: List of arbitrage opportunities
    """
    opportunities = []
    
    # Get all exchange names
    exchanges = list(prices.keys())
    
    # Compare each coin across all exchanges
    for coin in SUPPORTED_COINS:
        # Create list of exchanges with valid prices for this coin
        valid_exchanges = []
        for exchange in exchanges:
            if coin in prices[exchange] and prices[exchange][coin] is not None:
                valid_exchanges.append(exchange)
        
        # Compare prices between all pairs of exchanges
        for i in range(len(valid_exchanges)):
            for j in range(len(valid_exchanges)):
                if i != j:  # Don't compare exchange with itself
                    buy_exchange = valid_exchanges[i]
                    sell_exchange = valid_exchanges[j]
                    
                    buy_price = prices[buy_exchange][coin]
                    sell_price = prices[sell_exchange][coin]
                    
                    # Calculate profit percentage
                    profit_percent = ((sell_price - buy_price) / buy_price) * 100
                    
                    # Check if profitable (sell price > buy price)
                    if profit_percent > spread_threshold:
                        opportunity = {
                            'coin': coin,
                            'buy_exchange': buy_exchange,
                            'sell_exchange': sell_exchange,
                            'buy_price': buy_price,
                            'sell_price': sell_price,
                            'profit_percent': profit_percent
                        }
                        opportunities.append(opportunity)
    
    return opportunities