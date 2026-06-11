import logging
from datetime import datetime
from utils.indicators import (
    calculate_atr,
    calculate_support_resistance,
    identify_swing_highs_lows
)

logger = logging.getLogger(__name__)

class SMCAnalyzer:
    """
    Smart Money Concept analyzer
    Identifies order blocks, liquidity levels, and market structure
    """
    
    def __init__(self, min_structure_points=3):
        self.min_structure_points = min_structure_points
    
    def analyze_candles(self, candles):
        """
        Analyze candles for SMC signals
        
        Args:
            candles: List of candle data
        
        Returns:
            Dictionary with SMC analysis results
        """
        if len(candles) < 10:
            return None
        
        analysis = {
            'timestamp': datetime.now(),
            'order_blocks': self._identify_order_blocks(candles),
            'swing_points': self._identify_swing_points(candles),
            'market_structure': self._analyze_market_structure(candles),
            'liquidity_levels': self._identify_liquidity_levels(candles),
            'supply_demand': self._identify_supply_demand(candles)
        }
        
        return analysis
    
    def _identify_order_blocks(self, candles):
        """
        Identify order blocks (areas of previous buying/selling pressure)
        
        Order blocks are formed when:
        - Bearish: Price breaks down and closes below a demand zone
        - Bullish: Price breaks up and closes above a supply zone
        """
        order_blocks = {
            'bullish': [],  # Demand zones
            'bearish': []   # Supply zones
        }
        
        if len(candles) < 5:
            return order_blocks
        
        # Look for reversal patterns
        for i in range(5, len(candles) - 2):
            # Bullish order block (demand)
            if (candles[i]['close'] < candles[i]['open'] and  # Bearish candle
                candles[i+1]['close'] > candles[i]['close'] and  # Closes higher next candle
                candles[i+2]['close'] > candles[i+1]['close']):
                
                block = {
                    'type': 'bullish',
                    'high': max(candles[i]['high'], candles[i]['open']),
                    'low': min(candles[i]['low'], candles[i]['close']),
                    'index': i,
                    'timestamp': candles[i].get('time')
                }
                order_blocks['bullish'].append(block)
            
            # Bearish order block (supply)
            if (candles[i]['close'] > candles[i]['open'] and  # Bullish candle
                candles[i+1]['close'] < candles[i]['close'] and  # Closes lower next candle
                candles[i+2]['close'] < candles[i+1]['close']):
                
                block = {
                    'type': 'bearish',
                    'high': max(candles[i]['high'], candles[i]['close']),
                    'low': min(candles[i]['low'], candles[i]['open']),
                    'index': i,
                    'timestamp': candles[i].get('time')
                }
                order_blocks['bearish'].append(block)
        
        return order_blocks
    
    def _identify_swing_points(self, candles):
        """
        Identify swing highs and swing lows
        """
        swing_points = {
            'highs': [],
            'lows': []
        }
        
        if len(candles) < 5:
            return swing_points
        
        for i in range(2, len(candles) - 2):
            # Swing High
            if (candles[i]['high'] > candles[i-1]['high'] and
                candles[i]['high'] > candles[i-2]['high'] and
                candles[i]['high'] > candles[i+1]['high'] and
                candles[i]['high'] > candles[i+2]['high']):
                
                swing_points['highs'].append({
                    'price': candles[i]['high'],
                    'index': i,
                    'timestamp': candles[i].get('time')
                })
            
            # Swing Low
            if (candles[i]['low'] < candles[i-1]['low'] and
                candles[i]['low'] < candles[i-2]['low'] and
                candles[i]['low'] < candles[i+1]['low'] and
                candles[i]['low'] < candles[i+2]['low']):
                
                swing_points['lows'].append({
                    'price': candles[i]['low'],
                    'index': i,
                    'timestamp': candles[i].get('time')
                })
        
        return swing_points
    
    def _identify_liquidity_levels(self, candles):
        """
        Identify liquidity levels (support/resistance where smart money operates)
        """
        liquidity = {
            'resistance': [],
            'support': []
        }
        
        swing_points = self._identify_swing_points(candles)
        
        # Resistance = previous swing highs
        for high in swing_points['highs']:
            liquidity['resistance'].append(high['price'])
        
        # Support = previous swing lows
        for low in swing_points['lows']:
            liquidity['support'].append(low['price'])
        
        return liquidity
    
    def _analyze_market_structure(self, candles):
        """
        Analyze market structure (HH/HL for uptrend, LH/LL for downtrend)
        
        Returns:
            'uptrend', 'downtrend', or 'ranging'
        """
        swing_points = self._identify_swing_points(candles)
        
        if len(swing_points['highs']) < self.min_structure_points:
            return 'ranging'
        
        # Check for higher highs and higher lows (uptrend)
        recent_highs = swing_points['highs'][-self.min_structure_points:]
        recent_lows = swing_points['lows'][-self.min_structure_points:]
        
        # Uptrend: HH and HL
        highs_ascending = all(
            recent_highs[i]['price'] < recent_highs[i+1]['price']
            for i in range(len(recent_highs)-1)
        )
        lows_ascending = all(
            recent_lows[i]['price'] < recent_lows[i+1]['price']
            for i in range(len(recent_lows)-1)
        )
        
        if highs_ascending and lows_ascending:
            return 'uptrend'
        
        # Downtrend: LH and LL
        highs_descending = all(
            recent_highs[i]['price'] > recent_highs[i+1]['price']
            for i in range(len(recent_highs)-1)
        )
        lows_descending = all(
            recent_lows[i]['price'] > recent_lows[i+1]['price']
            for i in range(len(recent_lows)-1)
        )
        
        if highs_descending and lows_descending:
            return 'downtrend'
        
        return 'ranging'
    
    def _identify_supply_demand(self, candles):
        """
        Identify supply and demand zones
        """
        zones = {
            'supply': [],
            'demand': []
        }
        
        if len(candles) < 20:
            return zones
        
        # Demand zones: Large bullish candles or price rejection from lows
        for i in range(1, len(candles) - 1):
            body_size = abs(candles[i]['close'] - candles[i]['open'])
            total_size = candles[i]['high'] - candles[i]['low']
            
            # Strong bullish candle with small upper wick
            if (candles[i]['close'] > candles[i]['open'] and
                body_size > total_size * 0.6 and
                (candles[i]['high'] - candles[i]['close']) < total_size * 0.2):
                
                zones['demand'].append({
                    'high': candles[i]['high'],
                    'low': candles[i]['low'],
                    'strength': body_size / total_size
                })
            
            # Supply zones: Large bearish candles or price rejection from highs
            if (candles[i]['close'] < candles[i]['open'] and
                body_size > total_size * 0.6 and
                (candles[i]['close'] - candles[i]['low']) < total_size * 0.2):
                
                zones['supply'].append({
                    'high': candles[i]['high'],
                    'low': candles[i]['low'],
                    'strength': body_size / total_size
                })
        
        return zones
    
    def get_trading_signal(self, analysis, current_price):
        """
        Generate trading signal based on SMC analysis
        
        Returns:
            Dictionary with signal info or None
        """
        if not analysis:
            return None
        
        market_structure = analysis['market_structure']
        order_blocks = analysis['order_blocks']
        liquidity = analysis['liquidity_levels']
        
        # Bullish signal: Price at demand zone in uptrend
        if market_structure == 'uptrend' and order_blocks['bullish']:
            latest_demand = order_blocks['bullish'][-1]
            if latest_demand['low'] <= current_price <= latest_demand['high']:
                return {
                    'direction': 'BUY',
                    'type': 'order_block_demand',
                    'entry': current_price,
                    'support': latest_demand['low'],
                    'resistance': min(liquidity['resistance']) if liquidity['resistance'] else None
                }
        
        # Bearish signal: Price at supply zone in downtrend
        if market_structure == 'downtrend' and order_blocks['bearish']:
            latest_supply = order_blocks['bearish'][-1]
            if latest_supply['low'] <= current_price <= latest_supply['high']:
                return {
                    'direction': 'SELL',
                    'type': 'order_block_supply',
                    'entry': current_price,
                    'resistance': latest_supply['high'],
                    'support': max(liquidity['support']) if liquidity['support'] else None
                }
        
        return None
