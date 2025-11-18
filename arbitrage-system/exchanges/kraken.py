import requests
import time
import hashlib
import hmac
import base64
from config import KRAKEN_API_KEY, KRAKEN_SECRET_KEY

class KrakenAPI:
    def __init__(self):
        self.api_key = KRAKEN_API_KEY
        self.secret_key = KRAKEN_SECRET_KEY
        self.base_url = "https://api.kraken.com"
    
    def _get_signature(self, uri_path, data):
        postdata = data
        encoded = (str(postdata['nonce']) + postdata['pair'] + 
                  postdata['type'] + postdata['ordertype'] + 
                  postdata['volume']).encode()
        message = uri_path.encode() + hashlib.sha256(encoded).digest()
        mac = hmac.new(base64.b64decode(self.secret_key), message, hashlib.sha512)
        sigdigest = base64.b64encode(mac.digest())
        return sigdigest.decode()
    
    def get_price(self, symbol):
        """
        Get current price for a symbol
        :param symbol: Symbol in format like 'BTCUSDT' (Kraken format: XBTUSDT)
        :return: Price as float or None if error
        """
        try:
            # Kraken uses different symbol format
            kraken_symbol = symbol.replace('BTC', 'XBT')  # Kraken uses XBT for Bitcoin
            url = f"{self.base_url}/0/public/Ticker"
            params = {'pair': kraken_symbol}
            response = requests.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if 'result' in data and kraken_symbol in data['result']:
                    ticker = data['result'][kraken_symbol]
                    price = float(ticker['c'][0])  # 'c' is for closing price
                    return price
                else:
                    print(f"Kraken: No data for symbol {symbol}")
                    return None
            else:
                print(f"Kraken API error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error fetching price from Kraken for {symbol}: {str(e)}")
            return None
    
    def place_order(self, pair, side, volume, ordertype='market'):
        """
        Place an order on Kraken
        :param pair: Trading pair like 'XBTUSDT'
        :param side: 'buy' or 'sell'
        :param volume: Amount to trade
        :param ordertype: 'market' or 'limit'
        :return: Order response
        """
        try:
            urlpath = '/0/private/AddOrder'
            nonce = str(int(time.time() * 1000000))
            
            data = {
                'pair': pair,
                'type': side,
                'ordertype': ordertype,
                'volume': str(volume),
                'nonce': nonce
            }
            
            headers = {
                'API-Key': self.api_key,
                'API-Sign': self._get_signature(urlpath, data)
            }
            
            response = requests.post(f"{self.base_url}{urlpath}", 
                                   data=data, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Kraken order error: {response.status_code}, {response.text}")
                return None
        except Exception as e:
            print(f"Error placing order on Kraken: {str(e)}")
            return None

# Global instance
kraken_api = KrakenAPI()

def get_price(symbol):
    return kraken_api.get_price(symbol)

def place_order(pair, side, volume, ordertype='market'):
    return kraken_api.place_order(pair, side, volume, ordertype)