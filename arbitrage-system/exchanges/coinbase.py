import hmac
import hashlib
import time
import requests
import json
from config import COINBASE_API_KEY, COINBASE_SECRET_KEY, COINBASE_PASSPHRASE

class CoinbaseAPI:
    def __init__(self):
        self.api_key = COINBASE_API_KEY
        self.secret_key = COINBASE_SECRET_KEY
        self.passphrase = COINBASE_PASSPHRASE
        self.base_url = "https://api.exchange.coinbase.com"
    
    def _get_signature(self, timestamp, method, request_path, body=''):
        message = str(timestamp) + method + request_path + body
        hmac_key = hmac.new(
            self.secret_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        )
        signature_b64 = hmac_key.digest()
        return signature_b64.hex()
    
    def get_price(self, symbol):
        """
        Get current price for a symbol
        :param symbol: Symbol in format like 'BTC-USDT'
        :return: Price as float or None if error
        """
        try:
            url = f"{self.base_url}/products/{symbol}/ticker"
            response = requests.get(url)
            
            if response.status_code == 200:
                data = response.json()
                price = float(data.get('price', 0))
                return price
            else:
                print(f"Coinbase API error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error fetching price from Coinbase for {symbol}: {str(e)}")
            return None
    
    def place_order(self, symbol, side, size, order_type='market'):
        """
        Place an order on Coinbase
        :param symbol: Trading pair like 'BTC-USDT'
        :param side: 'buy' or 'sell'
        :param size: Amount to trade
        :param order_type: 'market' or 'limit'
        :return: Order response
        """
        try:
            timestamp = str(time.time())
            request_path = '/orders'
            
            order_data = {
                'client_oid': str(int(time.time() * 1000000)),
                'type': order_type,
                'side': side,
                'product_id': symbol,
                'size': str(size)
            }
            
            body = json.dumps(order_data)
            signature = self._get_signature(timestamp, 'POST', request_path, body)
            
            headers = {
                'CB-ACCESS-KEY': self.api_key,
                'CB-ACCESS-SIGN': signature,
                'CB-ACCESS-TIMESTAMP': timestamp,
                'CB-ACCESS-PASSPHRASE': self.passphrase,
                'Content-Type': 'application/json'
            }
            
            response = requests.post(f"{self.base_url}{request_path}", 
                                   headers=headers, data=body)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Coinbase order error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error placing order on Coinbase: {str(e)}")
            return None

# Global instance
coinbase_api = CoinbaseAPI()

def get_price(symbol):
    return coinbase_api.get_price(symbol)

def place_order(symbol, side, size, order_type='market'):
    return coinbase_api.place_order(symbol, side, size, order_type)