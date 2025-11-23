"""Market data fetching using CCXT library"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict, Any
import ccxt
import pandas as pd


@dataclass
class MarketData:
    """Container for market data"""
    pair: str
    current_price: float
    price_change_24h: float
    volume_24h: float
    high_24h: float
    low_24h: float
    ohlcv_data: Dict[str, pd.DataFrame]  # timeframe -> DataFrame
    timestamp: datetime


class MarketDataFetcher:
    """Fetches market data from cryptocurrency exchanges"""
    
    def __init__(self, config):
        self.config = config
        # Using Binance by default (no auth needed for public data)
        self.exchange = ccxt.binance({
            'enableRateLimit': True,
        })
    
    async def fetch(self, pair: str) -> MarketData:
        """
        Fetch comprehensive market data for a trading pair
        
        Args:
            pair: Trading pair (e.g., 'BTC/USDT')
        
        Returns:
            MarketData object with all relevant information
        """
        # Fetch ticker data
        ticker = await self._fetch_ticker(pair)
        
        # Fetch OHLCV data for all timeframes
        ohlcv_data = {}
        for timeframe_minutes in self.config.timeframes:
            timeframe_str = self._minutes_to_timeframe(timeframe_minutes)
            df = await self._fetch_ohlcv(pair, timeframe_str)
            ohlcv_data[timeframe_str] = df
        
        return MarketData(
            pair=pair,
            current_price=ticker['last'],
            price_change_24h=ticker.get('percentage', 0.0),
            volume_24h=ticker.get('quoteVolume', 0.0),
            high_24h=ticker.get('high', ticker['last']),
            low_24h=ticker.get('low', ticker['last']),
            ohlcv_data=ohlcv_data,
            timestamp=datetime.now(),
        )
    
    async def _fetch_ticker(self, pair: str) -> Dict[str, Any]:
        """Fetch current ticker information"""
        try:
            ticker = self.exchange.fetch_ticker(pair)
            return ticker
        except Exception as e:
            raise Exception(f"Failed to fetch ticker for {pair}: {e}")
    
    async def _fetch_ohlcv(self, pair: str, timeframe: str, limit: int = 100) -> pd.DataFrame:
        """Fetch OHLCV (candlestick) data"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(pair, timeframe, limit=limit)
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            return df
        except Exception as e:
            raise Exception(f"Failed to fetch OHLCV for {pair} ({timeframe}): {e}")
    
    @staticmethod
    def _minutes_to_timeframe(minutes: int) -> str:
        """Convert minutes to CCXT timeframe string"""
        if minutes < 60:
            return f"{minutes}m"
        elif minutes < 1440:
            return f"{minutes // 60}h"
        else:
            return f"{minutes // 1440}d"
