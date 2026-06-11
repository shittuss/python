import logging

logger = logging.getLogger(__name__)

class SignalFilter:
    """
    Advanced signal filtering to reduce false signals
    Implements multi-confirmation strategy
    """
    
    def __init__(self):
        self.min_confirmations = 2
    
    def filter_signal(self, signal, analysis, candles):
        """Apply multiple filters to validate signal"""
        if not signal or not analysis:
            return None
        
        confirmations = 0
        filters_passed = []
        
        if self._check_trend_alignment(signal, analysis):
            confirmations += 1
            filters_passed.append('trend_alignment')
        
        if self._check_momentum(signal, analysis):
            confirmations += 1
            filters_passed.append('momentum')
        
        if self._check_volatility(signal, analysis):
            confirmations += 1
            filters_passed.append('volatility_normal')
        
        if self._check_liquidity_proximity(signal, analysis):
            confirmations += 1
            filters_passed.append('near_liquidity')
        
        if self._check_ob_strength(signal, analysis):
            confirmations += 1
            filters_passed.append('strong_ob')
        
        if self._check_risk_reward(signal):
            confirmations += 1
            filters_passed.append('favorable_rr')
        
        if confirmations >= self.min_confirmations:
            signal['confirmation_score'] = confirmations
            signal['filters_passed'] = filters_passed
            signal['confidence'] = (confirmations / 6) * 100
            logger.info(f"Signal passed filters: {filters_passed} (Score: {confirmations}/6)")
            return signal
        
        logger.debug(f"Signal rejected - Only {confirmations} confirmations")
        return None
    
    def _check_trend_alignment(self, signal, analysis):
        """Verify signal aligns with market structure"""
        structure = analysis['market_structure']
        
        if signal['direction'] == 'BUY':
            return 'uptrend' in structure or 'strong_uptrend' in structure
        else:
            return 'downtrend' in structure or 'strong_downtrend' in structure
    
    def _check_momentum(self, signal, analysis):
        """Verify momentum supports the signal"""
        momentum = analysis['momentum']
        
        if not momentum or not momentum.get('momentum_direction'):
            return False
        
        if signal['direction'] == 'BUY':
            return momentum['momentum_direction'] in ['bullish', 'neutral']
        else:
            return momentum['momentum_direction'] in ['bearish', 'neutral']
    
    def _check_volatility(self, signal, analysis):
        """Ensure volatility is not too extreme"""
        volatility = analysis['volatility']
        vol_level = volatility.get('volatility_level', 'normal')
        
        return vol_level in ['low', 'normal']
    
    def _check_liquidity_proximity(self, signal, analysis):
        """Check if near identified liquidity levels"""
        liquidity = analysis['liquidity_levels']
        entry = signal['entry']
        
        if signal['direction'] == 'BUY' and liquidity['key_support']:
            distance_to_support = abs(entry - liquidity['key_support']) / entry
            if distance_to_support < 0.003:
                return True
        
        elif signal['direction'] == 'SELL' and liquidity['key_resistance']:
            distance_to_resistance = abs(entry - liquidity['key_resistance']) / entry
            if distance_to_resistance < 0.003:
                return True
        
        return True
    
    def _check_ob_strength(self, signal, analysis):
        """Verify order block has sufficient strength"""
        order_blocks = analysis['order_blocks']
        
        if signal['direction'] == 'BUY' and order_blocks['bullish']:
            latest_ob = order_blocks['bullish'][-1]
            return latest_ob.get('strength', 0) > 0.7
        
        elif signal['direction'] == 'SELL' and order_blocks['bearish']:
            latest_ob = order_blocks['bearish'][-1]
            return latest_ob.get('strength', 0) > 0.7
        
        return False
    
    def _check_risk_reward(self, signal):
        """Verify risk-reward ratio is acceptable"""
        entry = signal['entry']
        
        if signal['direction'] == 'BUY':
            stop_loss = signal['support']
            take_profit = signal['resistance']
            
            if not take_profit:
                return False
            
            risk = abs(entry - stop_loss)
            reward = abs(take_profit - entry)
        else:
            stop_loss = signal['resistance']
            take_profit = signal['support']
            
            if not take_profit:
                return False
            
            risk = abs(entry - stop_loss)
            reward = abs(entry - take_profit)
        
        if risk == 0:
            return False
        
        rr_ratio = reward / risk
        return rr_ratio >= 1.0


class TradeQualityScore:
    """Score and rank trades by quality"""
    
    @staticmethod
    def calculate_quality(signal, analysis):
        """Calculate trade quality score (0-100)"""
        score = 0
        
        signal_strength = signal.get('signal_strength', 1)
        score += min(25, signal_strength * 10)
        
        confirmations = signal.get('confirmation_score', 0)
        score += min(25, confirmations * 5)
        
        structure = analysis['market_structure']
        if 'strong' in structure:
            score += 25
        elif 'uptrend' in structure or 'downtrend' in structure:
            score += 15
        else:
            score += 5
        
        vol_level = analysis['volatility'].get('volatility_level', 'normal')
        if vol_level == 'low':
            score += 15
        elif vol_level == 'normal':
            score += 10
        else:
            score += 2
        
        momentum_dir = analysis['momentum'].get('momentum_direction')
        signal_dir = signal['direction']
        
        if (signal_dir == 'BUY' and momentum_dir == 'bullish') or \
           (signal_dir == 'SELL' and momentum_dir == 'bearish'):
            score += 10
        elif momentum_dir == 'neutral':
            score += 5
        
        return min(100, score)
