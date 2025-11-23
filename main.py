#!/usr/bin/env python3
"""
AI-Powered Crypto Day Trader Insights Tool
Generates actionable trading insights without executing trades
"""

import argparse
import asyncio
from datetime import datetime
from pathlib import Path

from src.config import Config
from src.market_data import MarketDataFetcher
from src.technical_analysis import TechnicalAnalyzer
from src.ai_insights import AIInsightGenerator
from src.reporter import InsightReporter


async def main():
    parser = argparse.ArgumentParser(
        description="AI-Powered Crypto Trading Insights Generator"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Path to configuration file",
    )
    parser.add_argument(
        "--pair",
        type=str,
        help="Specific trading pair to analyze (overrides config)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="insights",
        help="Output directory for reports",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Continuous monitoring mode",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=300,
        help="Update interval in seconds for watch mode",
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config = Config.from_file(args.config)
    
    # Override trading pair if specified
    if args.pair:
        config.trading_pairs = [args.pair]
    
    # Initialize components
    market_data = MarketDataFetcher(config)
    technical_analyzer = TechnicalAnalyzer(config)
    ai_generator = AIInsightGenerator(config)
    reporter = InsightReporter(config, output_dir=args.output)
    
    print(f"🤖 AI Crypto Trader Insights - Starting")
    print(f"📊 Monitoring: {', '.join(config.trading_pairs)}")
    print(f"💰 Max Trade: ${config.max_trade_amount:.2f}")
    print(f"🎯 Risk Tolerance: {config.risk_tolerance.upper()}")
    print("-" * 60)
    
    async def analyze_markets():
        """Run analysis for all configured trading pairs"""
        for pair in config.trading_pairs:
            try:
                print(f"\n🔍 Analyzing {pair}...")
                
                # Fetch market data
                market_data_result = await market_data.fetch(pair)
                
                # Perform technical analysis
                technical_signals = technical_analyzer.analyze(market_data_result)
                
                # Generate AI insights
                ai_insights = await ai_generator.generate(
                    pair=pair,
                    market_data=market_data_result,
                    technical_signals=technical_signals,
                )
                
                # Create and display report
                report = reporter.create_report(
                    pair=pair,
                    market_data=market_data_result,
                    technical_signals=technical_signals,
                    ai_insights=ai_insights,
                )
                
                reporter.display(report)
                reporter.save(report, pair)
                
            except Exception as e:
                print(f"❌ Error analyzing {pair}: {e}")
                continue
    
    if args.watch:
        print(f"👀 Watch mode enabled - updating every {args.interval}s")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"\n{'='*60}")
                print(f"🕐 Update: {timestamp}")
                print(f"{'='*60}")
                
                await analyze_markets()
                await asyncio.sleep(args.interval)
        except KeyboardInterrupt:
            print("\n\n👋 Shutting down...")
    else:
        await analyze_markets()
        print("\n✅ Analysis complete!")


if __name__ == "__main__":
    asyncio.run(main())
