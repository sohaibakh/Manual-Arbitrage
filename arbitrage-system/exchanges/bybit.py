import requests
import time
import hashlib
import hmac
from config import BYBIT_API_KEY, BYBIT_SECRET_KEY

class BybitAPI:
    def __init__(self):
        self.api_key = BYBIT_API_KEY
        self.secret_key = BYBIT_SECRET_KEY
        self.base_url = "https://api.bybit.com"
    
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
            url = f"{self.base_url}/v5/market/tickers"
            params = {'category': 'spot', 'symbol': symbol}
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if 'result' in data and 'list' in data['result'] and len(data['result']['list']) > 0:
                    price = float(data['result']['list'][0]['lastPrice'])
                    return price
                else:
                    print(f"Bybit: No data for symbol {symbol}")
                    return None
            else:
                print(f"Bybit API error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error fetching price from Bybit for {symbol}: {str(e)}")
            return None
    
    def place_order(self, symbol, side, qty, order_type='Market'):
        """
        Place an order on Bybit
        :param symbol: Trading pair like 'BTCUSDT'
        :param side: 'Buy' or 'Sell'
        :param qty: Amount to trade
        :param order_type: 'Market' or 'Limit'
        :return: Order response
        """
        try:
            timestamp = str(int(time.time() * 1000))
            params = {
                'category': 'spot',
                'symbol': symbol,
                'side': side,
                'orderType': order_type,
                'qty': str(qty),
                'timeInForce': 'GTC',
                'timestamp': timestamp,
                'api_key': self.api_key
            }
            
            # Create signature
            query_string = '&'.join([f"{key}={value}" for key, value in sorted(params.items())])
            signature = self._get_signature(query_string)
            params['sign'] = signature
            
            response = requests.post(f"{self.base_url}/v5/order/create", 
                                   data=params)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Bybit order error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error placing order on Bybit: {str(e)}")
            return None

# Global instance
bybit_api = BybitAPI()

def get_price(symbol):
    return bybit_api.get_price(symbol)

def place_order(symbol, side, qty, order_type='Market'):
    return bybit_api.place_order(symbol, side, qty, order_type)