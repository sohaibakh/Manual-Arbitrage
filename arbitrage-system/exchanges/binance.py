import requests
import time
import hashlib
import hmac
from config import BINANCE_API_KEY, BINANCE_SECRET_KEY

class BinanceAPI:
    def __init__(self):
        self.api_key = BINANCE_API_KEY
        self.secret_key = BINANCE_SECRET_KEY
        self.base_url = "https://api.binance.com"
    
    def _get_signature(self, params_str):
        return hmac.new(
            self.secret_key.encode('utf-8'),
            params_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def get_price(self, symbol):
        """
        Get current price for a symbol
        :param symbol: Symbol in format like 'BTCUSDT'
        :return: Price as float or None if error
        """
        try:
            url = f"{self.base_url}/api/v3/ticker/price"
            params = {'symbol': symbol}
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                price = float(data.get('price', 0))
                return price
            else:
                print(f"Binance API error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error fetching price from Binance for {symbol}: {str(e)}")
            return None
    
    def place_order(self, symbol, side, quantity, order_type='MARKET'):
        """
        Place an order on Binance
        :param symbol: Trading pair like 'BTCUSDT'
        :param side: 'BUY' or 'SELL'
        :param quantity: Amount to trade
        :param order_type: 'MARKET' or 'LIMIT'
        :return: Order response
        """
        try:
            timestamp = int(time.time() * 1000)
            params = {
                'symbol': symbol,
                'side': side,
                'type': order_type,
                'quantity': quantity,
                'timestamp': timestamp
            }
            
            query_string = '&'.join([f"{key}={value}" for key, value in params.items()])
            signature = self._get_signature(query_string)
            params['signature'] = signature
            
            headers = {'X-MBX-APIKEY': self.api_key}
            response = requests.post(f"{self.base_url}/api/v3/order", 
                                   params=params, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Binance order error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error placing order on Binance: {str(e)}")
            return None

# Global instance
binance_api = BinanceAPI()

def get_price(symbol):
    return binance_api.get_price(symbol)

def place_order(symbol, side, quantity, order_type='MARKET'):
    return binance_api.place_order(symbol, side, quantity, order_type)