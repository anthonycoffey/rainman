"""Technical analysis with various indicators"""

from dataclasses import dataclass
from typing import Dict, List
import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import BollingerBands
from ta.volume import VolumeWeightedAveragePrice


@dataclass
class TechnicalSignals:
    """Container for technical analysis signals"""
    pair: str
    timeframe_signals: Dict[str, Dict[str, float]]  # timeframe -> indicator -> value
    overall_score: float  # -1 (strong sell) to +1 (strong buy)
    signal: str  # "STRONG_BUY", "BUY", "NEUTRAL", "SELL", "STRONG_SELL"
    key_levels: Dict[str, float]  # support/resistance levels


class TechnicalAnalyzer:
    """Performs technical analysis on market data"""
    
    def __init__(self, config):
        self.config = config
    
    def analyze(self, market_data) -> TechnicalSignals:
        """
        Analyze market data using technical indicators
        
        Args:
            market_data: MarketData object
        
        Returns:
            TechnicalSignals with analysis results
        """
        timeframe_signals = {}
        scores = []
        
        # Analyze each timeframe
        for timeframe, df in market_data.ohlcv_data.items():
            signals = self._analyze_timeframe(df)
            timeframe_signals[timeframe] = signals
            scores.append(signals['score'])
        
        # Calculate overall score (weighted average, longer timeframes matter more)
        weights = [1, 2, 3][:len(scores)]  # Give more weight to longer timeframes
        overall_score = np.average(scores, weights=weights)
        
        # Determine signal
        signal = self._score_to_signal(overall_score)
        
        # Calculate key levels
        key_levels = self._calculate_key_levels(market_data)
        
        return TechnicalSignals(
            pair=market_data.pair,
            timeframe_signals=timeframe_signals,
            overall_score=overall_score,
            signal=signal,
            key_levels=key_levels,
        )
    
    def _analyze_timeframe(self, df: pd.DataFrame) -> Dict[str, float]:
        """Analyze a single timeframe"""
        close = df['close']
        high = df['high']
        low = df['low']
        volume = df['volume']
        
        signals = {}
        
        # RSI
        rsi = RSIIndicator(close, window=self.config.indicators['rsi_period'])
        rsi_value = rsi.rsi().iloc[-1]
        signals['rsi'] = rsi_value
        signals['rsi_signal'] = self._rsi_signal(rsi_value)
        
        # MACD
        macd = MACD(
            close,
            window_slow=self.config.indicators['macd_slow'],
            window_fast=self.config.indicators['macd_fast'],
            window_sign=self.config.indicators['macd_signal'],
        )
        macd_line = macd.macd().iloc[-1]
        macd_signal = macd.macd_signal().iloc[-1]
        signals['macd'] = macd_line
        signals['macd_signal'] = macd_signal
        signals['macd_histogram'] = macd.macd_diff().iloc[-1]
        signals['macd_cross'] = self._macd_signal(macd_line, macd_signal)
        
        # Bollinger Bands
        bb = BollingerBands(
            close,
            window=self.config.indicators['bb_period'],
            window_dev=self.config.indicators['bb_std'],
        )
        bb_upper = bb.bollinger_hband().iloc[-1]
        bb_lower = bb.bollinger_lband().iloc[-1]
        bb_middle = bb.bollinger_mavg().iloc[-1]
        current_price = close.iloc[-1]
        
        signals['bb_upper'] = bb_upper
        signals['bb_lower'] = bb_lower
        signals['bb_middle'] = bb_middle
        signals['bb_position'] = (current_price - bb_lower) / (bb_upper - bb_lower)
        signals['bb_signal'] = self._bb_signal(signals['bb_position'])
        
        # Moving Averages
        ema_20 = EMAIndicator(close, window=20).ema_indicator().iloc[-1]
        sma_50 = SMAIndicator(close, window=50).sma_indicator().iloc[-1]
        signals['ema_20'] = ema_20
        signals['sma_50'] = sma_50
        signals['ma_signal'] = self._ma_signal(current_price, ema_20, sma_50)
        
        # Volume
        volume_ma = SMAIndicator(volume, window=self.config.indicators['volume_ma_period']).sma_indicator().iloc[-1]
        current_volume = volume.iloc[-1]
        signals['volume_ratio'] = current_volume / volume_ma if volume_ma > 0 else 1.0
        signals['volume_signal'] = self._volume_signal(signals['volume_ratio'])
        
        # Calculate composite score for this timeframe
        score_components = [
            signals['rsi_signal'] * 0.25,
            signals['macd_cross'] * 0.25,
            signals['bb_signal'] * 0.2,
            signals['ma_signal'] * 0.2,
            signals['volume_signal'] * 0.1,
        ]
        signals['score'] = sum(score_components)
        
        return signals
    
    def _rsi_signal(self, rsi: float) -> float:
        """Convert RSI to signal score"""
        if rsi < 30:
            return 1.0  # Oversold - buy signal
        elif rsi < 40:
            return 0.5
        elif rsi > 70:
            return -1.0  # Overbought - sell signal
        elif rsi > 60:
            return -0.5
        else:
            return 0.0  # Neutral
    
    def _macd_signal(self, macd: float, signal: float) -> float:
        """Convert MACD to signal score"""
        diff = macd - signal
        if diff > 0:
            return min(diff / abs(signal) if signal != 0 else 1.0, 1.0)
        else:
            return max(diff / abs(signal) if signal != 0 else -1.0, -1.0)
    
    def _bb_signal(self, position: float) -> float:
        """Convert Bollinger Band position to signal"""
        if position < 0.2:
            return 1.0  # Near lower band - buy
        elif position > 0.8:
            return -1.0  # Near upper band - sell
        else:
            return (0.5 - position) * 2  # Linear scale
    
    def _ma_signal(self, price: float, ema: float, sma: float) -> float:
        """Moving average crossover signal"""
        score = 0.0
        
        # Price vs EMA
        if price > ema:
            score += 0.5
        else:
            score -= 0.5
        
        # EMA vs SMA
        if ema > sma:
            score += 0.5
        else:
            score -= 0.5
        
        return score
    
    def _volume_signal(self, ratio: float) -> float:
        """Volume signal based on ratio to average"""
        if ratio > 1.5:
            return 0.5  # High volume - confirmation
        elif ratio > 2.0:
            return 1.0  # Very high volume - strong confirmation
        elif ratio < 0.5:
            return -0.5  # Low volume - weak signal
        else:
            return 0.0
    
    def _score_to_signal(self, score: float) -> str:
        """Convert numeric score to signal label"""
        if score > 0.6:
            return "STRONG_BUY"
        elif score > 0.2:
            return "BUY"
        elif score < -0.6:
            return "STRONG_SELL"
        elif score < -0.2:
            return "SELL"
        else:
            return "NEUTRAL"
    
    def _calculate_key_levels(self, market_data) -> Dict[str, float]:
        """Calculate support and resistance levels"""
        # Use the longest timeframe for key levels
        longest_tf = list(market_data.ohlcv_data.keys())[-1]
        df = market_data.ohlcv_data[longest_tf]
        
        current_price = market_data.current_price
        
        # Simple pivot point calculation
        high = df['high'].iloc[-1]
        low = df['low'].iloc[-1]
        close = df['close'].iloc[-1]
        
        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        r2 = pivot + (high - low)
        s1 = 2 * pivot - high
        s2 = pivot - (high - low)
        
        return {
            'current': current_price,
            'pivot': pivot,
            'resistance_1': r1,
            'resistance_2': r2,
            'support_1': s1,
            'support_2': s2,
        }
