import os
from dotenv import load_dotenv

def load_environment():
    """
    Load environment variables from .env file
    """
    load_dotenv()
    
    required_keys = [
        'COINBASE_API_KEY',
        'COINBASE_SECRET_KEY',
        'BINANCE_API_KEY',
        'BINANCE_SECRET_KEY',
        'KRAKEN_API_KEY',
        'KRAKEN_SECRET_KEY',
        'BYBIT_API_KEY',
        'BYBIT_SECRET_KEY'
    ]
    
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        raise ValueError(f"Missing required environment variables: {missing_keys}")
    
    return True