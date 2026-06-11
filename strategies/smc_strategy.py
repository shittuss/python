import logging
from core.smc_analyzer import SMCAnalyzer
from core.order_manager import OrderManager
from core.deriv_api import DerivAPI
from config.settings import PRIMARY_TIMEFRAME, ENTRY_TIMEFRAME, EUR_PAIRS
from config.risk_params import (
    MAX_DAILY_LOSS_PERCENT,
    MAX_DAILY_TRADES,
    ACCOUNT_SIZE
)

logger = logging.getLogger(__name__)

class SMCStrategy:
    """
    Smart Money Concept Trading Strategy
    """
    
    def __init__(self):
        self.analyzer = SMCAnalyzer()
        self.order_manager = OrderManager()
        self.deriv_api = DerivAPI()
        self.daily_trades = 0
        self.daily_loss = 0
        self.account_balance = ACCOUNT_SIZE
    
    def initialize(self):
        """
        Initialize the strategy
        """
        logger.info("Initializing SMC Strategy...")
        
        # Connect to Deriv API
        if not self.deriv_api.connect():
            logger.error("Failed to connect to Deriv API")
            return False
        
        logger.info("SMC Strategy initialized successfully")
        return True
    
    def analyze_pair(self, symbol):
        """
        Analyze a trading pair for signals
        
        Args:
            symbol: Trading symbol (e.g., 'frxEURUSD')
        
        Returns:
            Trading signal or None
        """
        try:
            # Fetch candles from Deriv API
            candles = self.deriv_api.get_candles(symbol, PRIMARY_TIMEFRAME)
            
            if not candles:
                logger.warning(f"No candles received for {symbol}")
                return None
            
            # Get current price (close of last candle)
            current_price = candles[-1]['close']
            
            # Analyze with SMC
            analysis = self.analyzer.analyze_candles(candles)
            
            if not analysis:
                return None
            
            # Get trading signal
            signal = self.analyzer.get_trading_signal(analysis, current_price)
            
            return signal
        
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    def scan_pairs(self):
        """
        Scan all EUR pairs for trading signals
        
        Returns:
            List of trading signals
        """
        signals = []
        
        for pair in EUR_PAIRS:
            # Convert to Deriv API symbol format (e.g., 'frxEURUSD')
            symbol = f'frx{pair}'
            
            signal = self.analyze_pair(symbol)
            if signal:
                signal['symbol'] = pair
                signals.append(signal)
        
        return signals
    
    def execute_trade(self, signal, account_balance=None):
        """
        Execute a trade based on the signal
        
        Args:
            signal: Trading signal from analyzer
            account_balance: Current account balance
        
        Returns:
            Order object or None
        """
        # Check daily trade limit
        if self.daily_trades >= MAX_DAILY_TRADES:
            logger.warning(f"Daily trade limit ({MAX_DAILY_TRADES}) reached")
            return None
        
        # Check daily loss limit
        if self.daily_loss >= ACCOUNT_SIZE * (MAX_DAILY_LOSS_PERCENT / 100):
            logger.warning(f"Daily loss limit reached ({self.daily_loss})")
            return None
        
        if account_balance is None:
            account_balance = self.account_balance
        
        try:
            # Create order
            if signal['direction'] == 'BUY':
                stop_loss = signal['support']
            else:
                stop_loss = signal['resistance']
            
            order = self.order_manager.create_order(
                symbol=signal['symbol'],
                direction=signal['direction'],
                entry_price=signal['entry'],
                stop_loss=stop_loss,
                account_balance=account_balance
            )
            
            if not order:
                return None
            
            # Open position
            position = self.order_manager.open_position(order)
            
            self.daily_trades += 1
            
            return position
        
        except Exception as e:
            logger.error(f"Error executing trade: {e}")
            return None
    
    def update_positions(self, current_prices):
        """
        Update open positions and check for SL/TP hits
        
        Args:
            current_prices: Dictionary of current prices {symbol: price}
        """
        open_positions = self.order_manager.get_open_positions()
        
        for position in open_positions:
            symbol = position['symbol']
            if symbol not in current_prices:
                continue
            
            current_price = current_prices[symbol]
            
            # Check stop loss
            if self.order_manager.check_stop_loss(position, current_price):
                closed_pos = self.order_manager.close_position(position['id'], position['stop_loss'])
                if closed_pos and closed_pos['profit_loss'] < 0:
                    self.daily_loss += abs(closed_pos['profit_loss'])
                logger.info(f"Position closed on stop loss: {symbol}")
            
            # Check take profit
            elif self.order_manager.check_take_profit(position, current_price):
                self.order_manager.close_position(position['id'], position['take_profit'])
                logger.info(f"Position closed on take profit: {symbol}")
    
    def reset_daily_counters(self):
        """
        Reset daily counters (call at market open)
        """
        self.daily_trades = 0
        self.daily_loss = 0
        logger.info("Daily counters reset")
    
    def get_strategy_statistics(self):
        """
        Get strategy performance statistics
        """
        return self.order_manager.get_statistics()
    
    def shutdown(self):
        """
        Shutdown the strategy
        """
        logger.info("Shutting down SMC Strategy...")
        self.deriv_api.disconnect()
        logger.info("Strategy shut down")
