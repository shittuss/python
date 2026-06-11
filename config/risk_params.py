# Risk Management Parameters
# Configure these according to your trading plan

# Account Configuration
ACCOUNT_SIZE = 1000  # USD - Change this to your actual account size
RISK_PER_TRADE_PERCENT = 1.0  # Risk 1% per trade
RISK_TO_REWARD_RATIO = 1.5  # For every 1 unit risk, aim for 1.5 units reward

# Position Sizing
MAX_POSITION_SIZE = 0.5  # Maximum position size as % of account
MIN_POSITION_SIZE = 0.01  # Minimum position size in lots

# Daily Limits
MAX_DAILY_LOSS_PERCENT = 2.0  # Stop trading if lost 2% in a day
MAX_DAILY_TRADES = 5  # Maximum trades per day
MAX_OPEN_POSITIONS = 2  # Maximum concurrent open positions

# Stop Loss & Take Profit
SL_PIPS = 50  # Stop loss in pips (configurable per signal)
TP_MULTIPLIER = 1.5  # Take profit = SL * TP_MULTIPLIER

# Order Block Configuration
OB_CONFIRMATION_BARS = 2  # Bars to confirm order block break
LIQUIDITY_LEVEL_DISTANCE = 20  # Pips from swing for liquidity level

# Market Structure
MIN_STRUCTURE_POINTS = 3  # Minimum points for valid structure (HH/HL or LH/LL)

# Volatility Adjustment
ADJUST_FOR_VOLATILITY = True  # Scale position size based on ATR
VOLATILITY_ATR_PERIOD = 14  # ATR period for volatility calculation

def calculate_position_size(entry_price, stop_loss_price, account_balance=None):
    """
    Calculate position size based on risk parameters
    
    Args:
        entry_price: Entry price for the trade
        stop_loss_price: Stop loss price
        account_balance: Current account balance (uses ACCOUNT_SIZE if None)
    
    Returns:
        Position size in lots
    """
    if account_balance is None:
        account_balance = ACCOUNT_SIZE
    
    risk_amount = account_balance * (RISK_PER_TRADE_PERCENT / 100)
    pips_at_risk = abs(entry_price - stop_loss_price) * 10000  # Convert to pips
    
    position_size = risk_amount / pips_at_risk
    
    # Apply limits
    position_size = max(MIN_POSITION_SIZE, min(position_size, MAX_POSITION_SIZE))
    
    return position_size

def calculate_take_profit(entry_price, stop_loss_price, direction='buy'):
    """
    Calculate take profit based on risk-to-reward ratio
    
    Args:
        entry_price: Entry price
        stop_loss_price: Stop loss price
        direction: 'buy' or 'sell'
    
    Returns:
        Take profit price
    """
    risk_pips = abs(entry_price - stop_loss_price)
    reward_pips = risk_pips * RISK_TO_REWARD_RATIO
    
    if direction == 'buy':
        tp = entry_price + reward_pips
    else:
        tp = entry_price - reward_pips
    
    return tp
