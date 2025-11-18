from arbitrage.price_fetcher import get_single_price

def check_slippage(buy_exchange, sell_exchange, coin, max_slippage_percent=0.5):
    """
    Re-fetch prices to ensure the trade is still profitable after considering slippage
    :param buy_exchange: Exchange to buy from
    :param sell_exchange: Exchange to sell to
    :param coin: Coin to trade
    :param max_slippage_percent: Maximum acceptable slippage
    :return: True if trade is still profitable, False otherwise
    """
    try:
        # Re-fetch prices
        buy_price = get_single_price(buy_exchange, coin)
        sell_price = get_single_price(sell_exchange, coin)
        
        if buy_price is None or sell_price is None:
            print(f"Could not fetch current prices for {coin}")
            return False
        
        # Calculate current profit percentage
        current_profit_percent = ((sell_price - buy_price) / buy_price) * 100
        
        # Check if still profitable and above slippage threshold
        if current_profit_percent > max_slippage_percent:
            return True
        else:
            print(f"Slippage check failed: current profit {current_profit_percent:.2f}% is below threshold {max_slippage_percent}%")
            return False
    except Exception as e:
        print(f"Error during slippage check: {str(e)}")
        return False