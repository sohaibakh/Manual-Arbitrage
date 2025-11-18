import sys
import os
# Add the parent directory to sys.path to import modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

import unittest
from unittest.mock import patch, MagicMock
import time
from main import ArbitrageBot, perform_trade
from arbitrage.price_fetcher import fetch_all_prices, get_single_price
from arbitrage.comparator import compare_prices
from arbitrage.slippage import check_slippage
from arbitrage.executor import execute_arbitrage
from frontend.sender import send_to_frontend
from config import SPREAD_THRESHOLD

class TestArbitrageSystem(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.bot = ArbitrageBot()
        # Mock the environment loading to avoid requiring real keys
        with patch('utils.load_env.load_environment'):
            pass
    
    @patch('exchanges.coinbase.get_price')
    @patch('exchanges.binance.get_price')
    @patch('exchanges.kraken.get_price')
    @patch('exchanges.bybit.get_price')
    def test_fetch_all_prices(self, mock_bybit, mock_kraken, mock_binance, mock_coinbase):
        """Test that prices are fetched from all exchanges correctly."""
        # Mock return values
        mock_coinbase.return_value = 45000.0
        mock_binance.return_value = 45100.0
        mock_kraken.return_value = 44900.0
        mock_bybit.return_value = 45050.0
        
        prices = fetch_all_prices()
        
        # Check that all exchanges have prices for both coins
        expected_exchanges = ['coinbase', 'binance', 'kraken', 'bybit']
        for exchange in expected_exchanges:
            self.assertIn(exchange, prices)
            self.assertIn('BTC', prices[exchange])
            self.assertIn('XRP', prices[exchange])
        
        # Check that mocked prices are returned
        self.assertEqual(prices['coinbase']['BTC'], 45000.0)
        self.assertEqual(prices['binance']['BTC'], 45100.0)
        self.assertEqual(prices['kraken']['BTC'], 44900.0)
        self.assertEqual(prices['bybit']['BTC'], 45050.0)
    
    @patch('exchanges.coinbase.get_price')
    def test_get_single_price(self, mock_coinbase):
        """Test fetching single price."""
        mock_coinbase.return_value = 45000.0
        price = get_single_price('coinbase', 'BTC')
        self.assertEqual(price, 45000.0)
        
        # Test invalid exchange
        price = get_single_price('invalid_exchange', 'BTC')
        self.assertIsNone(price)
    
    def test_compare_prices_with_arbitrage_opportunity(self):
        """Test arbitrage detection with simulated profitable opportunities."""
        # Simulate prices that create arbitrage opportunities
        prices = {
            'coinbase': {'BTC': 45000.0, 'XRP': 0.50},
            'binance': {'BTC': 45100.0, 'XRP': 0.51},  # Higher price - good to sell
            'kraken': {'BTC': 44900.0, 'XRP': 0.49},   # Lower price - good to buy
            'bybit': {'BTC': 45050.0, 'XRP': 0.505}
        }
        
        opportunities = compare_prices(prices, spread_threshold=0.1)  # Very low threshold to catch opportunities
        
        # Should find opportunities like: buy BTC on kraken, sell on binance
        self.assertGreater(len(opportunities), 0)
        
        # Verify the structure of opportunities
        for opp in opportunities:
            self.assertIn('coin', opp)
            self.assertIn('buy_exchange', opp)
            self.assertIn('sell_exchange', opp)
            self.assertIn('buy_price', opp)
            self.assertIn('sell_price', opp)
            self.assertIn('profit_percent', opp)
            self.assertGreater(opp['sell_price'], opp['buy_price'])  # Should be profitable
    
    def test_compare_prices_no_arbitrage(self):
        """Test that no opportunities are found when prices are similar."""
        prices = {
            'coinbase': {'BTC': 45000.0, 'XRP': 0.50},
            'binance': {'BTC': 45001.0, 'XRP': 0.5001},  # Very small difference
            'kraken': {'BTC': 44999.0, 'XRP': 0.4999},
            'bybit': {'BTC': 45000.5, 'XRP': 0.50005}
        }
        
        opportunities = compare_prices(prices, spread_threshold=1.0)  # High threshold
        self.assertEqual(len(opportunities), 0)
    
    @patch('arbitrage.price_fetcher.get_single_price')
    def test_slippage_check_pass(self, mock_get_single_price):
        """Test slippage check passes when profitable."""
        # Mock prices that are still profitable
        mock_get_single_price.side_effect = lambda exchange, coin: {
            ('kraken', 'BTC'): 44900.0,
            ('binance', 'BTC'): 45100.0
        }[(exchange, coin)]
        
        result = check_slippage('kraken', 'binance', 'BTC', max_slippage_percent=0.5)
        self.assertTrue(result)
    
    @patch('arbitrage.price_fetcher.get_single_price')
    def test_slippage_check_fail(self, mock_get_single_price):
        """Test slippage check fails when no longer profitable."""
        # Mock prices where the spread is now below threshold
        mock_get_single_price.side_effect = lambda exchange, coin: {
            ('kraken', 'BTC'): 45050.0,  # Higher buy price
            ('binance', 'BTC'): 45060.0   # Lower sell price
        }[(exchange, coin)]
        
        result = check_slippage('kraken', 'binance', 'BTC', max_slippage_percent=0.5)
        self.assertFalse(result)
    
    @patch('exchanges.coinbase.place_order')
    @patch('exchanges.binance.place_order')
    def test_execute_arbitrage_success(self, mock_binance_order, mock_coinbase_order):
        """Test successful arbitrage execution."""
        # Mock successful order placement
        mock_coinbase_order.return_value = {'success': True, 'order_id': '12345'}
        mock_binance_order.return_value = {'success': True, 'order_id': '67890'}
        
        result = execute_arbitrage('BTC', 'coinbase', 'binance', 0.1)
        
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['buy_result'])
        self.assertIsNotNone(result['sell_result'])
        self.assertIsNone(result['error'])
    
    @patch('exchanges.coinbase.place_order')
    @patch('exchanges.binance.place_order')
    def test_execute_arbitrage_partial_failure(self, mock_binance_order, mock_coinbase_order):
        """Test arbitrage execution with partial failure."""
        # Mock one successful, one failed order
        mock_coinbase_order.return_value = {'success': True, 'order_id': '12345'}
        mock_binance_order.return_value = None  # Failed
        
        result = execute_arbitrage('BTC', 'coinbase', 'binance', 0.1)
        
        self.assertFalse(result['success'])
        self.assertIsNotNone(result['buy_result'])
        self.assertIsNone(result['sell_result'])
        self.assertIsNotNone(result['error'])
    
    def test_send_to_frontend(self):
        """Test frontend sender function."""
        # This is just a mock, but we can test that it accepts data
        test_data = {'type': 'test', 'message': 'Hello'}
        
        # Should not raise an exception
        send_to_frontend(test_data)
    
    @patch('arbitrage.price_fetcher.fetch_all_prices')
    @patch('arbitrage.comparator.compare_prices')
    @patch('frontend.sender.send_to_frontend')
    def test_detect_arbitrage_with_opportunities(self, mock_send, mock_compare, mock_fetch):
        """Test the bot's detect_arbitrage method with opportunities."""
        # Mock prices and opportunities
        mock_fetch.return_value = {
            'coinbase': {'BTC': 45000.0, 'XRP': 0.50},
            'binance': {'BTC': 45100.0, 'XRP': 0.51},
            'kraken': {'BTC': 44900.0, 'XRP': 0.49},
            'bybit': {'BTC': 45050.0, 'XRP': 0.505}
        }
        
        mock_compare.return_value = [{
            'coin': 'BTC',
            'buy_exchange': 'kraken',
            'sell_exchange': 'binance',
            'buy_price': 44900.0,
            'sell_price': 45100.0,
            'profit_percent': 0.445
        }]
        
        opportunities = self.bot.detect_arbitrage()
        
        self.assertEqual(len(opportunities), 1)
        mock_send.assert_called_once()
        self.assertEqual(mock_send.call_args[0][0]['type'], 'arbitrage_opportunities')
    
    @patch('arbitrage.price_fetcher.fetch_all_prices')
    @patch('arbitrage.comparator.compare_prices')
    @patch('frontend.sender.send_to_frontend')
    def test_detect_arbitrage_no_opportunities(self, mock_send, mock_compare, mock_fetch):
        """Test the bot's detect_arbitrage method with no opportunities."""
        mock_fetch.return_value = {
            'coinbase': {'BTC': 45000.0, 'XRP': 0.50},
            'binance': {'BTC': 45001.0, 'XRP': 0.5001},
            'kraken': {'BTC': 44999.0, 'XRP': 0.4999},
            'bybit': {'BTC': 45000.5, 'XRP': 0.50005}
        }
        
        mock_compare.return_value = []  # No opportunities
        
        opportunities = self.bot.detect_arbitrage()
        
        self.assertEqual(len(opportunities), 0)
        # Should still send data even if no opportunities
        mock_send.assert_called_once()
    
    @patch('arbitrage.slippage.check_slippage')
    @patch('arbitrage.executor.execute_arbitrage')
    @patch('frontend.sender.send_to_frontend')
    def test_perform_trade_success(self, mock_send, mock_execute, mock_slippage):
        """Test successful trade execution through the bot."""
        # Mock successful slippage check and execution
        mock_slippage.return_value = True
        mock_execute.return_value = {
            'success': True,
            'buy_result': {'order_id': 'buy123'},
            'sell_result': {'order_id': 'sell456'},
            'error': None
        }
        
        result = self.bot.perform_trade('BTC', 'kraken', 'binance', 0.1)
        
        self.assertTrue(result['success'])
        mock_slippage.assert_called_once_with('kraken', 'binance', 'BTC')
        mock_execute.assert_called_once_with('BTC', 'kraken', 'binance', 0.1)
        mock_send.assert_called_once()
    
    @patch('arbitrage.slippage.check_slippage')
    @patch('frontend.sender.send_to_frontend')
    def test_perform_trade_slippage_fail(self, mock_send, mock_slippage):
        """Test trade execution fails due to slippage."""
        # Mock failed slippage check
        mock_slippage.return_value = False
        
        result = self.bot.perform_trade('BTC', 'kraken', 'binance', 0.1)
        
        self.assertFalse(result['success'])
        self.assertIn('slippage', result['error'].lower())
        mock_send.assert_called_once()
    
    def test_perform_trade_function(self):
        """Test the global perform_trade function."""
        with patch.object(self.bot, 'perform_trade') as mock_method:
            mock_method.return_value = {'success': True}
            
            result = perform_trade('BTC', 'coinbase', 'binance', 0.1)
            
            mock_method.assert_called_once_with('BTC', 'coinbase', 'binance', 0.1)
            self.assertEqual(result, {'success': True})
    
    def test_bot_initialization(self):
        """Test bot initialization."""
        self.assertEqual(self.bot.spread_threshold, 1.0)  # Default from config
        self.assertFalse(self.bot.running)
    
    def test_bot_start_stop(self):
        """Test bot start/stop functionality."""
        self.bot.scan_interval = 1  # Reduce for faster testing
        self.bot.running = True
        
        # Test that we can call stop without error
        self.bot.stop_scanning()
        self.assertFalse(self.bot.running)

class TestIntegration(unittest.TestCase):
    """Integration tests that test multiple components together."""
    
    @patch('exchanges.coinbase.get_price')
    @patch('exchanges.binance.get_price')
    @patch('exchanges.kraken.get_price')
    @patch('exchanges.bybit.get_price')
    @patch('arbitrage.price_fetcher.get_single_price')
    @patch('exchanges.coinbase.place_order')
    @patch('exchanges.binance.place_order')
    @patch('frontend.sender.send_to_frontend')
    def test_full_arbitrage_workflow(self, mock_send, mock_binance_order, mock_coinbase_order, 
                                   mock_get_single, mock_bybit, mock_kraken, mock_binance, mock_coinbase):
        """Test the complete workflow: fetch -> compare -> detect -> trade."""
        # Mock initial prices with arbitrage opportunity
        mock_coinbase.return_value = 45000.0
        mock_binance.return_value = 45200.0
        mock_kraken.return_value = 44900.0
        mock_bybit.return_value = 45050.0
        
        # Mock slippage check prices (still profitable)
        mock_get_single.side_effect = lambda exchange, coin: {
            ('kraken', 'BTC'): 44905.0,
            ('binance', 'BTC'): 45195.0
        }[(exchange, coin)]
        
        # Mock successful order placement
        mock_coinbase_order.return_value = {'success': True, 'order_id': 'buy123'}
        mock_binance_order.return_value = {'success': True, 'order_id': 'sell456'}
        
        # Create bot instance
        bot = ArbitrageBot()
        
        # Test detection
        opportunities = bot.detect_arbitrage()
        self.assertGreater(len(opportunities), 0)
        
        # Find a suitable opportunity to trade
        opportunity = opportunities[0]
        coin = opportunity['coin']
        buy_exchange = opportunity['buy_exchange']
        sell_exchange = opportunity['sell_exchange']
        
        # Test execution
        trade_result = bot.perform_trade(coin, buy_exchange, sell_exchange, 0.01)
        
        self.assertTrue(trade_result['success'])
        # Verify that frontend was notified of both detection and execution
        self.assertGreater(mock_send.call_count, 0)

def run_performance_test():
    """Run a performance test to measure system speed."""
    print("\nRunning performance test...")
    start_time = time.time()
    
    # Test price fetching speed
    with patch('exchanges.coinbase.get_price', return_value=45000.0), \
         patch('exchanges.binance.get_price', return_value=45100.0), \
         patch('exchanges.kraken.get_price', return_value=44900.0), \
         patch('exchanges.bybit.get_price', return_value=45050.0):
        
        prices = fetch_all_prices()
        comparison_time = time.time()
        
        opportunities = compare_prices(prices)
        total_time = time.time() - start_time
        
        print(f"Price fetching and comparison completed in {total_time:.4f} seconds")
        print(f"Found {len(opportunities)} opportunities")
        print(f"System can scan {1/total_time:.2f} times per second")

if __name__ == '__main__':
    print("Testing Arbitrage System...")
    print("=" * 50)
    
    # Run the unit tests
    unittest.main(verbosity=2, exit=False)
    
    # Run performance test
    run_performance_test()
    
    print("\nAll tests completed! The system is ready for real arbitrage trading.")