"""Configuration management for the trading insights tool"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any
import yaml


@dataclass
class Config:
    """Trading insights configuration"""
    
    # Trading parameters
    max_trade_amount: float
    min_trade_amount: float
    max_position_size_pct: float
    stop_loss_pct: float
    take_profit_pct: float
    trading_pairs: List[str]
    risk_tolerance: str
    
    # Analysis parameters
    timeframes: List[int]
    indicators: Dict[str, Any]
    
    # AI settings
    ai_provider: str
    ai_model: str
    ai_temperature: float
    ai_max_tokens: int
    
    # Alert settings
    strong_buy_threshold: float
    buy_threshold: float
    sell_threshold: float
    strong_sell_threshold: float
    enable_console: bool
    enable_file: bool
    
    @classmethod
    def from_file(cls, config_path: str) -> "Config":
        """Load configuration from YAML file"""
        path = Path(config_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        
        return cls(
            max_trade_amount=data["trading"]["max_trade_amount"],
            min_trade_amount=data["trading"]["min_trade_amount"],
            max_position_size_pct=data["trading"]["max_position_size_pct"],
            stop_loss_pct=data["trading"]["stop_loss_pct"],
            take_profit_pct=data["trading"]["take_profit_pct"],
            trading_pairs=data["trading"]["trading_pairs"],
            risk_tolerance=data["trading"]["risk_tolerance"],
            timeframes=data["analysis"]["timeframes"],
            indicators=data["analysis"]["indicators"],
            ai_provider=data["analysis"]["ai"]["provider"],
            ai_model=data["analysis"]["ai"]["model"],
            ai_temperature=data["analysis"]["ai"]["temperature"],
            ai_max_tokens=data["analysis"]["ai"]["max_tokens"],
            strong_buy_threshold=data["alerts"]["strong_buy_threshold"],
            buy_threshold=data["alerts"]["buy_threshold"],
            sell_threshold=data["alerts"]["sell_threshold"],
            strong_sell_threshold=data["alerts"]["strong_sell_threshold"],
            enable_console=data["alerts"]["enable_console"],
            enable_file=data["alerts"]["enable_file"],
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "trading": {
                "max_trade_amount": self.max_trade_amount,
                "min_trade_amount": self.min_trade_amount,
                "max_position_size_pct": self.max_position_size_pct,
                "stop_loss_pct": self.stop_loss_pct,
                "take_profit_pct": self.take_profit_pct,
                "trading_pairs": self.trading_pairs,
                "risk_tolerance": self.risk_tolerance,
            },
            "analysis": {
                "timeframes": self.timeframes,
                "indicators": self.indicators,
            },
        }
