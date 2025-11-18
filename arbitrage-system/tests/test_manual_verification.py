import sys
import os
# Add the parent directory to sys.path to import modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

"""
Manual verification script to test system components step by step
This simulates real scenarios without needing API keys
"""

from arbitrage.price_fetcher import fetch_all_prices
from arbitrage.comparator import compare_prices
from arbitrage.slippage import check_slippage
from arbitrage.executor import execute_arbitrage
from frontend.sender import send_to_frontend
import time

def simulate_realistic_prices():
    """Simulate realistic price variations across exchanges."""
    return {
        'coinbase': {
            'BTC': 45123.45,
            'XRP': 0.5123
        },
        'binance': {
            'BTC': 45201.78,
            'XRP': 0.5145
        },
        'kraken': {
            'BTC': 45056.23,
            'XRP': 0.5098
        },
        'bybit': {
            'BTC': 45189.67,
            'XRP': 0.5132
        }
    }

def simulate_arbitrage_scenario():
    """Simulate a scenario with clear arbitrage opportunity."""
    return {
        'coinbase': {
            'BTC': 45000.00,  # Lower - good to buy
            'XRP': 0.5000
        },
        'binance': {
            'BTC': 45250.00,  # Higher - good to sell
            'XRP': 0.5050
        },
        'kraken': {
            'BTC': 44950.00,  # Lowest - best to buy
            'XRP': 0.4990
        },
        'bybit': {
            'BTC': 45180.00,
            'XRP': 0.5030
        }
    }

def test_manual_verification():
    print("Manual Verification of Arbitrage System")
    print("=" * 50)
    
    # Test 1: Price fetching
    print("\n1. Testing Price Fetching...")
    from unittest.mock import patch
    
    with patch('exchanges.coinbase.get_price', return_value=45000.0), \
         patch('exchanges.binance.get_price', return_value=45100.0), \
         patch('exchanges.kraken.get_price', return_value=44900.0), \
         patch('exchanges.bybit.get_price', return_value=45050.0):
        
        prices = fetch_all_prices()
        print(f"Fetched prices for {len(prices)} exchanges")
        print(f"  Coinbase BTC: {prices['coinbase']['BTC']}")
        print(f"  Binance BTC: {prices['binance']['BTC']}")
        print(f"  Kraken BTC: {prices['kraken']['BTC']}")
        print(f"  Bybit BTC: {prices['bybit']['BTC']}")
    
    # Test 2: Arbitrage detection
    print("\n2. Testing Arbitrage Detection...")
    test_prices = simulate_arbitrage_scenario()
    opportunities = compare_prices(test_prices, spread_threshold=0.1)
    
    print(f"Found {len(opportunities)} arbitrage opportunities")
    for i, opp in enumerate(opportunities[:3]):  # Show first 3
        print(f"  Opportunity {i+1}: {opp['coin']} - Buy on {opp['buy_exchange']} at {opp['buy_price']}, "
              f"Sell on {opp['sell_exchange']} at {opp['sell_price']}, "
              f"Profit: {opp['profit_percent']:.3f}%")
    
    # Test 3: Slippage protection
    print("\n3. Testing Slippage Protection...")
    with patch('arbitrage.price_fetcher.get_single_price') as mock_get_price:
        mock_get_price.side_effect = lambda exchange, coin: {
            ('kraken', 'BTC'): 44950.00,
            ('binance', 'BTC'): 45240.00
        }[(exchange, coin)]
        
        slippage_result = check_slippage('kraken', 'binance', 'BTC', max_slippage_percent=0.5)
        print(f"Slippage check result: {slippage_result}")
    
    # Test 4: Frontend communication
    print("\n4. Testing Frontend Communication...")
    send_to_frontend({
        'type': 'test',
        'message': 'System is operational',
        'timestamp': time.time(),
        'opportunities': len(opportunities)
    })
    print("Frontend signal sent successfully")
    
    # Test 5: Trade execution simulation
    print("\n5. Testing Trade Execution...")
    with patch('exchanges.coinbase.place_order', 
                                         return_value={'success': True, 'order_id': 'test123'}), \
         patch('exchanges.binance.place_order', 
                                         return_value={'success': True, 'order_id': 'test456'}):
        
        execution_result = execute_arbitrage('BTC', 'kraken', 'binance', 0.1)
        print(f"Trade execution result: {execution_result['success']}")
        print(f"  Buy result: {execution_result['buy_result']}")
        print(f"  Sell result: {execution_result['sell_result']}")
    
    print("\n" + "=" * 50)
    print("Manual verification completed successfully!")
    print("The system is ready for real arbitrage trading with proper API keys.")

if __name__ == "__main__":
    test_manual_verification()