import sys
import os
# Add the parent directory to sys.path to import modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

"""Test configuration values"""
from config import SPREAD_THRESHOLD, SUPPORTED_COINS, EXCHANGE_PAIRS

def test_config_values():
    """Test that configuration values are properly set."""
    print("Testing Configuration Values:")
    print(f"Spread Threshold: {SPREAD_THRESHOLD}")
    print(f"Supported Coins: {SUPPORTED_COINS}")
    print(f"Exchange Pairs: {EXCHANGE_PAIRS}")
    
    # Verify all required exchanges are configured
    required_exchanges = ['coinbase', 'binance', 'kraken', 'bybit']
    for exchange in required_exchanges:
        assert exchange in EXCHANGE_PAIRS, f"Missing {exchange} in EXCHANGE_PAIRS"
        assert 'BTC' in EXCHANGE_PAIRS[exchange], f"Missing BTC for {exchange}"
        assert 'XRP' in EXCHANGE_PAIRS[exchange], f"Missing XRP for {exchange}"
    
    print("Configuration test passed!")

if __name__ == "__main__":
    test_config_values()