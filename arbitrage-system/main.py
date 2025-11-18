import time
import threading
from utils.load_env import load_environment
from arbitrage.price_fetcher import fetch_all_prices
from arbitrage.comparator import compare_prices
from arbitrage.slippage import check_slippage
from arbitrage.executor import execute_arbitrage
from frontend.sender import send_to_frontend
from config import SPREAD_THRESHOLD

class ArbitrageBot:
    def __init__(self):
        # Load environment variables
        load_environment()
        self.spread_threshold = SPREAD_THRESHOLD
        self.running = False
        self.scan_interval = 30  # seconds
    
    def detect_arbitrage(self):
        """
        Main function to detect arbitrage opportunities
        """
        try:
            # Fetch prices from all exchanges
            prices = fetch_all_prices()
            
            # Compare prices to find arbitrage opportunities
            opportunities = compare_prices(prices, self.spread_threshold)
            
            # Send opportunities to frontend
            if opportunities:
                send_to_frontend({
                    'type': 'arbitrage_opportunities',
                    'opportunities': opportunities,
                    'timestamp': time.time()
                })
                print(f"Found {len(opportunities)} arbitrage opportunities")
                for opp in opportunities:
                    print(f"  {opp['coin']}: Buy on {opp['buy_exchange']} at {opp['buy_price']}, "
                          f"Sell on {opp['sell_exchange']} at {opp['sell_price']}, "
                          f"Profit: {opp['profit_percent']:.2f}%")
            else:
                print("No arbitrage opportunities found")
            
            return opportunities
        except Exception as e:
            print(f"Error in arbitrage detection: {str(e)}")
            return []
    
    def perform_trade(self, coin, buy_exchange, sell_exchange, amount):
        """
        Called when frontend user clicks trade button
        :param coin: Coin to trade
        :param buy_exchange: Exchange to buy from
        :param sell_exchange: Exchange to sell to
        :param amount: Amount to trade
        :return: Trade result
        """
        try:
            print(f"Initiating trade: Buy {amount} {coin} on {buy_exchange}, Sell on {sell_exchange}")
            
            # Run slippage check
            if not check_slippage(buy_exchange, sell_exchange, coin):
                result = {
                    'success': False,
                    'error': 'Slippage check failed - trade no longer profitable'
                }
                send_to_frontend({
                    'type': 'trade_result',
                    'result': result
                })
                return result
            
            # Execute the arbitrage trade
            trade_result = execute_arbitrage(coin, buy_exchange, sell_exchange, amount)
            
            # Send result to frontend
            send_to_frontend({
                'type': 'trade_result',
                'result': trade_result
            })
            
            return trade_result
        except Exception as e:
            error_result = {
                'success': False,
                'error': f"Error performing trade: {str(e)}"
            }
            send_to_frontend({
                'type': 'trade_result',
                'result': error_result
            })
            return error_result
    
    def start_scanning(self):
        """
        Start continuous scanning for arbitrage opportunities
        """
        self.running = True
        print(f"Starting arbitrage scanner with {self.scan_interval}s interval and {self.spread_threshold}% threshold")
        
        while self.running:
            try:
                self.detect_arbitrage()
                time.sleep(self.scan_interval)
            except KeyboardInterrupt:
                print("\nStopping arbitrage scanner...")
                self.running = False
            except Exception as e:
                print(f"Error in main loop: {str(e)}")
                time.sleep(5)  # Wait before retrying
    
    def stop_scanning(self):
        """
        Stop the arbitrage scanner
        """
        self.running = False

# Global bot instance
bot = ArbitrageBot()

def perform_trade(coin, buy_exchange, sell_exchange, amount):
    """
    Function to be called when frontend user clicks trade button
    """
    return bot.perform_trade(coin, buy_exchange, sell_exchange, amount)

if __name__ == "__main__":
    # Start the arbitrage scanner
    bot.start_scanning()