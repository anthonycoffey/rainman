"""Report generation and display for trading insights"""

from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
import json


@dataclass
class InsightReport:
    """Complete insight report"""
    timestamp: str
    pair: str
    market_summary: Dict[str, Any]
    technical_analysis: Dict[str, Any]
    ai_insights: Dict[str, Any]
    action_items: list[str]


class InsightReporter:
    """Creates and displays insight reports"""
    
    def __init__(self, config, output_dir: str = "insights"):
        self.config = config
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def create_report(self, pair: str, market_data, technical_signals, ai_insights) -> InsightReport:
        """Create a comprehensive insight report"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Market summary
        market_summary = {
            "current_price": market_data.current_price,
            "price_change_24h": market_data.price_change_24h,
            "volume_24h": market_data.volume_24h,
            "high_24h": market_data.high_24h,
            "low_24h": market_data.low_24h,
        }
        
        # Technical analysis summary
        technical_analysis = {
            "signal": technical_signals.signal,
            "score": technical_signals.overall_score,
            "key_levels": technical_signals.key_levels,
            "timeframes": {},
        }
        
        for tf, signals in technical_signals.timeframe_signals.items():
            technical_analysis["timeframes"][tf] = {
                "rsi": signals['rsi'],
                "macd_histogram": signals['macd_histogram'],
                "bb_position": signals['bb_position'],
                "volume_ratio": signals['volume_ratio'],
            }
        
        # AI insights
        ai_insights_dict = asdict(ai_insights)
        
        # Generate action items
        action_items = self._generate_action_items(
            market_data, technical_signals, ai_insights
        )
        
        return InsightReport(
            timestamp=timestamp,
            pair=pair,
            market_summary=market_summary,
            technical_analysis=technical_analysis,
            ai_insights=ai_insights_dict,
            action_items=action_items,
        )
    
    def display(self, report: InsightReport):
        """Display report to console"""
        if not self.config.enable_console:
            return
        
        print(f"\n{'='*60}")
        print(f"📊 {report.pair} - Trading Insights")
        print(f"🕐 {report.timestamp}")
        print(f"{'='*60}")
        
        # Market overview
        ms = report.market_summary
        print(f"\n💰 Market Overview:")
        print(f"  Price: ${ms['current_price']:.2f}")
        print(f"  24h Change: {ms['price_change_24h']:+.2f}%")
        print(f"  24h Range: ${ms['low_24h']:.2f} - ${ms['high_24h']:.2f}")
        print(f"  24h Volume: ${ms['volume_24h']:,.0f}")
        
        # Technical signals
        ta = report.technical_analysis
        signal_emoji = {
            "STRONG_BUY": "🚀",
            "BUY": "📈",
            "NEUTRAL": "⚖️",
            "SELL": "📉",
            "STRONG_SELL": "🔻",
        }
        
        print(f"\n📊 Technical Analysis:")
        print(f"  Signal: {signal_emoji.get(ta['signal'], '•')} {ta['signal']}")
        print(f"  Score: {ta['score']:.2f}")
        
        print(f"\n  Key Levels:")
        for level, price in ta['key_levels'].items():
            if level in ['support_1', 'support_2']:
                print(f"    {level}: ${price:.2f} 🛡️")
            elif level in ['resistance_1', 'resistance_2']:
                print(f"    {level}: ${price:.2f} 🚧")
        
        # AI Insights
        ai = report.ai_insights
        print(f"\n🤖 AI Insights:")
        print(f"  Confidence: {ai['confidence']*100:.0f}%")
        print(f"  Risk: {ai['risk_assessment']}")
        print(f"\n  📝 Summary:")
        print(f"    {ai['summary']}")
        print(f"\n  💡 Recommendation:")
        print(f"    {ai['recommendation']}")
        
        print(f"\n  🎯 Trade Setup:")
        print(f"    Entry Points: {', '.join(f'${p:.2f}' for p in ai['entry_points'])}")
        print(f"    Stop Loss: ${ai['stop_loss']:.2f}")
        print(f"    Take Profit: {', '.join(f'${p:.2f}' for p in ai['take_profit'])}")
        print(f"    Timeframe: {ai['timeframe_suggestion']}")
        
        # Action items
        if report.action_items:
            print(f"\n✅ Action Items:")
            for i, item in enumerate(report.action_items, 1):
                print(f"  {i}. {item}")
        
        print(f"\n{'='*60}\n")
    
    def save(self, report: InsightReport, pair: str):
        """Save report to file"""
        if not self.config.enable_file:
            return
        
        # Create pair-specific directory
        pair_safe = pair.replace("/", "_")
        pair_dir = self.output_dir / pair_safe
        pair_dir.mkdir(exist_ok=True)
        
        # Save as JSON with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"insight_{timestamp}.json"
        filepath = pair_dir / filename
        
        with open(filepath, "w") as f:
            json.dump(asdict(report), f, indent=2)
        
        # Also save as "latest.json" for easy access
        latest_path = pair_dir / "latest.json"
        with open(latest_path, "w") as f:
            json.dump(asdict(report), f, indent=2)
        
        print(f"💾 Report saved: {filepath}")
    
    def _generate_action_items(self, market_data, technical_signals, ai_insights) -> list[str]:
        """Generate actionable items based on analysis"""
        items = []
        
        signal = technical_signals.signal
        confidence = ai_insights.confidence
        
        if signal in ["STRONG_BUY", "BUY"] and confidence > 0.6:
            items.append(f"Set buy limit orders at: {', '.join(f'${p:.2f}' for p in ai_insights.entry_points)}")
            items.append(f"Set stop loss at ${ai_insights.stop_loss:.2f} ({self.config.stop_loss_pct}%)")
            items.append(f"Set take profit targets at: {', '.join(f'${p:.2f}' for p in ai_insights.take_profit)}")
            items.append(f"Position size: max ${self.config.max_trade_amount}")
        
        elif signal in ["STRONG_SELL", "SELL"] and confidence > 0.6:
            items.append("Consider closing long positions or opening shorts (if enabled)")
            items.append(f"Watch for bounce at support: ${technical_signals.key_levels['support_1']:.2f}")
        
        else:
            items.append("Wait for clearer signals before entering")
            items.append(f"Monitor key levels: ${technical_signals.key_levels['support_1']:.2f} / ${technical_signals.key_levels['resistance_1']:.2f}")
        
        # Always add monitoring suggestion
        items.append(f"Re-evaluate in {ai_insights.timeframe_suggestion}")
        
        return items
