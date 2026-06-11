import os
from dotenv import load_dotenv

load_dotenv()

# Deriv API Settings
DERIV_API_TOKEN = os.getenv('DERIV_API_TOKEN', '')
DERIV_ACCOUNT_ID = os.getenv('DERIV_ACCOUNT_ID', '')
DERIV_APP_ID = os.getenv('DERIV_APP_ID', '1089')
DERIV_API_URL = 'wss://ws.derivws.com/websockets/v3'

# Trading Settings
TRADING_ENABLED = os.getenv('TRADING_ENABLED', 'False').lower() == 'true'
LIVE_TRADING = os.getenv('LIVE_TRADING', 'False').lower() == 'true'
BACKTEST_MODE = os.getenv('BACKTEST_MODE', 'True').lower() == 'true'

# EUR Pairs to Trade
EUR_PAIRS = [
    'EURUSD',
    'EURGBP',
    'EURJPY',
    'EURCHF',
    'EURCAD',
    'EURAUD',
    'EURNZD'
]

# Timeframes (in minutes)
TIMEFRAMES = [5, 15, 60, 240, 1440]  # 5m, 15m, 1h, 4h, daily
PRIMARY_TIMEFRAME = 240  # 4-hour chart for trend
ENTRY_TIMEFRAME = 15    # 15-minute for entries

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'logs/trading_bot.log'

# Candle History
CANDLE_HISTORY_LIMIT = 500  # Number of candles to fetch for analysis
