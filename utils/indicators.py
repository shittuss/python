import math

def calculate_atr(candles, period=14):
    """
    Calculate Average True Range (ATR)
    
    Args:
        candles: List of candle data
        period: ATR period
    
    Returns:
        ATR value
    """
    if len(candles) < period:
        return None
    
    tr_values = []
    
    for i in range(1, len(candles)):
        high = candles[i]['high']
        low = candles[i]['low']
        prev_close = candles[i-1]['close']
        
        tr = max(
            high - low,
            abs(high - prev_close),
            abs(low - prev_close)
        )
        tr_values.append(tr)
    
    atr = sum(tr_values[-period:]) / period
    return atr

def calculate_support_resistance(candles, period=20):
    """
    Calculate support and resistance levels
    
    Args:
        candles: List of candle data
        period: Lookback period
    
    Returns:
        Dictionary with support and resistance
    """
    if len(candles) < period:
        return None
    
    recent_candles = candles[-period:]
    
    support = min(c['low'] for c in recent_candles)
    resistance = max(c['high'] for c in recent_candles)
    
    return {
        'support': support,
        'resistance': resistance,
        'midpoint': (support + resistance) / 2
    }

def identify_swing_highs_lows(candles, lookback=5):
    """
    Identify swing highs and lows
    
    Args:
        candles: List of candle data
        lookback: Number of candles to look back/forward
    
    Returns:
        Dictionary with swing points
    """
    swing_points = {'highs': [], 'lows': []}
    
    if len(candles) < lookback * 2 + 1:
        return swing_points
    
    for i in range(lookback, len(candles) - lookback):
        # Check for swing high
        is_swing_high = all(
            candles[i]['high'] > candles[j]['high']
            for j in range(i - lookback, i + lookback + 1)
            if j != i
        )
        
        if is_swing_high:
            swing_points['highs'].append({
                'price': candles[i]['high'],
                'index': i
            })
        
        # Check for swing low
        is_swing_low = all(
            candles[i]['low'] < candles[j]['low']
            for j in range(i - lookback, i + lookback + 1)
            if j != i
        )
        
        if is_swing_low:
            swing_points['lows'].append({
                'price': candles[i]['low'],
                'index': i
            })
    
    return swing_points

def calculate_ema(candles, period=20):
    """
    Calculate Exponential Moving Average (EMA)
    
    Args:
        candles: List of candle data
        period: EMA period
    
    Returns:
        EMA value
    """
    if len(candles) < period:
        return None
    
    closes = [c['close'] for c in candles]
    
    # Simple Moving Average for first EMA
    sma = sum(closes[-period:]) / period
    
    multiplier = 2 / (period + 1)
    ema = sma
    
    for i in range(len(closes) - period, len(closes)):
        ema = closes[i] * multiplier + ema * (1 - multiplier)
    
    return ema

def calculate_rsi(candles, period=14):
    """
    Calculate Relative Strength Index (RSI)
    
    Args:
        candles: List of candle data
        period: RSI period
    
    Returns:
        RSI value
    """
    if len(candles) < period + 1:
        return None
    
    closes = [c['close'] for c in candles]
    
    gains = []
    losses = []
    
    for i in range(1, len(closes)):
        change = closes[i] - closes[i-1]
        if change > 0:
            gains.append(change)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(change))
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100 if avg_gain > 0 else 0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi
