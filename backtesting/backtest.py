import logging
from datetime import datetime, timedelta
from core.smc_analyzer import SMCAnalyzer
from core.order_manager import OrderManager
from config.settings import PRIMARY_TIMEFRAME
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SMCBacktester:
    """
    Backtest the SMC strategy on historical data
    """
    
    def __init__(self):
        self.analyzer = SMCAnalyzer()
        self.order_manager = OrderManager()
    
    def run_backtest(self, candles, initial_balance=1000):
        """
        Run backtest on historical candles
        
        Args:
            candles: List of historical candle data
            initial_balance: Starting account balance
        
        Returns:
            Backtest results
        """
        logger.info(f"Starting backtest with {len(candles)} candles...")
        
        current_balance = initial_balance
        results = []
        
        # Process candles
        for i in range(100, len(candles)):
            current_candles = candles[:i+1]
            current_price = candles[i]['close']
            
            # Analyze
            analysis = self.analyzer.analyze_candles(current_candles)
            if not analysis:
                continue
            
            # Get signal
            signal = self.analyzer.get_trading_signal(analysis, current_price)
            if not signal:
                continue
            
            # Create order
            if signal['direction'] == 'BUY':
                stop_loss = signal['support']
            else:
                stop_loss = signal['resistance']
            
            order = self.order_manager.create_order(
                symbol='EURUSD',
                direction=signal['direction'],
                entry_price=signal['entry'],
                stop_loss=stop_loss,
                account_balance=current_balance
            )
            
            if not order:
                continue
            
            # Open position
            position = self.order_manager.open_position(order)
            
            # Check for exit in next candles
            for j in range(i+1, min(i+100, len(candles))):
                next_price = candles[j]['close']
                
                # Check SL
                if self.order_manager.check_stop_loss(position, next_price):
                    closed_pos = self.order_manager.close_position(position['id'], position['stop_loss'])
                    current_balance += closed_pos['profit_loss']
                    results.append(closed_pos)
                    break
                
                # Check TP
                elif self.order_manager.check_take_profit(position, next_price):
                    closed_pos = self.order_manager.close_position(position['id'], position['take_profit'])
                    current_balance += closed_pos['profit_loss']
                    results.append(closed_pos)
                    break
        
        # Generate report
        self._generate_report(results, initial_balance, current_balance)
        
        return results
    
    def _generate_report(self, results, initial_balance, final_balance):
        """
        Generate and print backtest report
        """
        if not results:
            logger.info("No trades executed in backtest")
            return
        
        total_return = final_balance - initial_balance
        return_percent = (total_return / initial_balance) * 100
        
        winning_trades = [r for r in results if r['profit_loss'] > 0]
        losing_trades = [r for r in results if r['profit_loss'] < 0]
        
        logger.info("\n" + "="*50)
        logger.info("BACKTEST RESULTS")
        logger.info("="*50)
        logger.info(f"Initial Balance: ${initial_balance:.2f}")
        logger.info(f"Final Balance: ${final_balance:.2f}")
        logger.info(f"Total Return: ${total_return:.2f} ({return_percent:.2f}%)")
        logger.info(f"\nTotal Trades: {len(results)}")
        logger.info(f"Winning Trades: {len(winning_trades)}")
        logger.info(f"Losing Trades: {len(losing_trades)}")
        logger.info(f"Win Rate: {(len(winning_trades)/len(results)*100):.2f}%")
        
        if winning_trades:
            avg_win = sum(t['profit_loss'] for t in winning_trades) / len(winning_trades)
            logger.info(f"\nAverage Win: ${avg_win:.2f}")
        
        if losing_trades:
            avg_loss = sum(t['profit_loss'] for t in losing_trades) / len(losing_trades)
            logger.info(f"Average Loss: ${avg_loss:.2f}")
        
        logger.info("="*50 + "\n")

if __name__ == "__main__":
    logger.info("Backtest module loaded. Use run_backtest() to execute.")
