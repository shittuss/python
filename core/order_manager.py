import logging
from datetime import datetime
from config.risk_params import (
    calculate_position_size,
    calculate_take_profit,
    MAX_OPEN_POSITIONS
)

logger = logging.getLogger(__name__)

class OrderManager:
    """
    Manages order placement, execution, and position tracking
    """
    
    def __init__(self):
        self.open_positions = []
        self.closed_positions = []
        self.trade_history = []
    
    def create_order(self, symbol, direction, entry_price, stop_loss, account_balance=None):
        """
        Create a new trade order
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            direction: 'BUY' or 'SELL'
            entry_price: Entry price
            stop_loss: Stop loss price
            account_balance: Current account balance
        
        Returns:
            Order object or None
        """
        # Check position limits
        if len(self.open_positions) >= MAX_OPEN_POSITIONS:
            logger.warning(f"Max open positions ({MAX_OPEN_POSITIONS}) reached")
            return None
        
        # Calculate position size
        position_size = calculate_position_size(entry_price, stop_loss, account_balance)
        if position_size <= 0:
            logger.error("Invalid position size")
            return None
        
        # Calculate take profit
        take_profit = calculate_take_profit(entry_price, stop_loss, direction.lower())
        
        # Create order
        order = {
            'id': len(self.trade_history) + 1,
            'symbol': symbol,
            'direction': direction,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_size,
            'status': 'PENDING',
            'created_at': datetime.now(),
            'entry_time': None,
            'exit_price': None,
            'exit_time': None,
            'profit_loss': None,
            'profit_loss_percent': None
        }
        
        return order
    
    def open_position(self, order):
        """
        Open a position (mark order as executed)
        
        Args:
            order: Order object
        
        Returns:
            Updated order
        """
        if not order:
            return None
        
        order['status'] = 'OPEN'
        order['entry_time'] = datetime.now()
        self.open_positions.append(order)
        
        logger.info(f"Position opened: {order['symbol']} {order['direction']} @ {order['entry_price']}")
        logger.info(f"Position size: {order['position_size']}, SL: {order['stop_loss']}, TP: {order['take_profit']}")
        
        return order
    
    def close_position(self, position_id, exit_price):
        """
        Close an open position
        
        Args:
            position_id: ID of the position to close
            exit_price: Exit price
        
        Returns:
            Updated position with P&L
        """
        position = None
        for i, pos in enumerate(self.open_positions):
            if pos['id'] == position_id:
                position = pos
                self.open_positions.pop(i)
                break
        
        if not position:
            logger.error(f"Position {position_id} not found")
            return None
        
        position['exit_price'] = exit_price
        position['exit_time'] = datetime.now()
        position['status'] = 'CLOSED'
        
        # Calculate P&L
        if position['direction'] == 'BUY':
            position['profit_loss'] = (exit_price - position['entry_price']) * position['position_size']
        else:
            position['profit_loss'] = (position['entry_price'] - exit_price) * position['position_size']
        
        position['profit_loss_percent'] = (position['profit_loss'] / position['entry_price']) * 100
        
        self.closed_positions.append(position)
        
        logger.info(f"Position closed: {position['symbol']} @ {exit_price}")
        logger.info(f"P&L: {position['profit_loss']:.2f} USD ({position['profit_loss_percent']:.2f}%)")
        
        return position
    
    def check_stop_loss(self, position, current_price):
        """
        Check if position hit stop loss
        
        Args:
            position: Position object
            current_price: Current market price
        
        Returns:
            True if stop loss hit, False otherwise
        """
        if position['direction'] == 'BUY':
            return current_price <= position['stop_loss']
        else:
            return current_price >= position['stop_loss']
    
    def check_take_profit(self, position, current_price):
        """
        Check if position hit take profit
        
        Args:
            position: Position object
            current_price: Current market price
        
        Returns:
            True if take profit hit, False otherwise
        """
        if position['direction'] == 'BUY':
            return current_price >= position['take_profit']
        else:
            return current_price <= position['take_profit']
    
    def get_open_positions(self):
        """
        Get all open positions
        """
        return self.open_positions
    
    def get_trade_history(self):
        """
        Get all trades (open and closed)
        """
        return self.open_positions + self.closed_positions
    
    def get_statistics(self):
        """
        Calculate trading statistics
        
        Returns:
            Dictionary with statistics
        """
        if not self.closed_positions:
            return None
        
        closed = self.closed_positions
        winning_trades = [p for p in closed if p['profit_loss'] > 0]
        losing_trades = [p for p in closed if p['profit_loss'] < 0]
        
        total_pnl = sum(p['profit_loss'] for p in closed)
        total_trades = len(closed)
        win_rate = (len(winning_trades) / total_trades * 100) if total_trades > 0 else 0
        
        avg_win = sum(p['profit_loss'] for p in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(p['profit_loss'] for p in losing_trades) / len(losing_trades) if losing_trades else 0
        
        profit_factor = abs(avg_win * len(winning_trades) / (avg_loss * len(losing_trades))) if losing_trades and avg_loss != 0 else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate_percent': win_rate,
            'total_pnl': total_pnl,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor
        }
