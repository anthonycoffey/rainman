# 🤖 RainMan - AI-Powered Crypto Day Trader Insights

An intelligent crypto trading insights generator that combines technical analysis with AI to provide actionable trading recommendations. **No automatic trading** - you maintain full control while getting data-driven insights.

## Features

- 📊 **Real-time market data** from major exchanges (Binance)
- 🔍 **Technical analysis** with multiple indicators (RSI, MACD, Bollinger Bands, Moving Averages)
- 🤖 **AI-powered insights** using GPT-4 or Claude (optional)
- 📈 **Multi-timeframe analysis** (15m, 1h, 4h)
- 🎯 **Actionable trade setups** with entry, stop loss, and take profit levels
- ⚙️ **Fully configurable** risk parameters
- 📝 **Detailed reports** saved as JSON
- 👀 **Watch mode** for continuous monitoring

## Installation

1. **Clone and navigate to the repo:**
```bash
cd D:\repos\rainman
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure API keys (optional, for AI features):**

Create a `.env` file in the project root:
```bash
# For OpenAI (GPT-4)
OPENAI_API_KEY=your_api_key_here

# OR for Anthropic (Claude)
ANTHROPIC_API_KEY=your_api_key_here
```

**Note:** The tool works without AI keys - it will use rule-based fallback logic.

## Configuration

Edit `config.yaml` to customize:

- **Max trade amount** - Maximum USD per trade
- **Risk tolerance** - low/medium/high
- **Stop loss & take profit** - Percentage targets
- **Trading pairs** - Which crypto pairs to monitor
- **Timeframes** - Analysis intervals
- **AI settings** - Model selection and parameters

## Usage

### Basic analysis (single run):
```bash
python main.py
```

### Analyze specific pair:
```bash
python main.py --pair BTC/USDT
```

### Watch mode (continuous monitoring):
```bash
python main.py --watch --interval 300
```

### Custom config file:
```bash
python main.py --config my_config.yaml
```

### Save to specific directory:
```bash
python main.py --output reports/
```

## Output

The tool generates:

1. **Console output** with:
   - Market overview (price, volume, 24h change)
   - Technical signals (RSI, MACD, Bollinger Bands, etc.)
   - AI-powered insights and recommendations
   - Specific entry/exit prices
   - Action items checklist

2. **JSON reports** saved to `insights/` directory:
   - Timestamped detailed reports
   - `latest.json` for each pair
   - Complete technical and AI analysis data

## Example Output

```
🤖 AI Crypto Trader Insights - Starting
📊 Monitoring: BTC/USDT, ETH/USDT
💰 Max Trade: $1000.00
🎯 Risk Tolerance: MEDIUM
------------------------------------------------------------

🔍 Analyzing BTC/USDT...

============================================================
📊 BTC/USDT - Trading Insights
🕐 2025-11-10 10:43:15
============================================================

💰 Market Overview:
  Price: $43,250.00
  24h Change: +2.45%
  24h Range: $42,100.00 - $43,500.00
  24h Volume: $28,450,000,000

📊 Technical Analysis:
  Signal: 📈 BUY
  Score: 0.65

  Key Levels:
    support_1: $42,800.00 🛡️
    resistance_1: $43,800.00 🚧

🤖 AI Insights:
  Confidence: 75%
  Risk: MEDIUM

  📝 Summary:
    BTC/USDT showing bullish momentum with RSI at 58.5...

  🎯 Trade Setup:
    Entry Points: $42,950.00, $42,500.00
    Stop Loss: $42,200.00
    Take Profit: $44,500.00, $45,200.00
    Timeframe: 1h-4h swing

✅ Action Items:
  1. Set buy limit orders at: $42,950.00, $42,500.00
  2. Set stop loss at $42,200.00 (2%)
  3. Set take profit targets at: $44,500.00, $45,200.00
  4. Position size: max $1000
  5. Re-evaluate in 1h-4h swing
```

## Safety Features

- ❌ **No automatic trading** - all trades must be executed manually
- ⚠️ **Risk warnings** clearly displayed
- 🛡️ **Stop loss recommendations** always included
- 📊 **Confidence scores** to gauge signal strength
- 💾 **Full audit trail** with saved reports

## Technical Indicators Used

- **RSI** (Relative Strength Index) - Overbought/oversold conditions
- **MACD** (Moving Average Convergence Divergence) - Trend momentum
- **Bollinger Bands** - Volatility and price levels
- **EMA/SMA** - Moving average crossovers
- **Volume analysis** - Confirmation signals
- **Support/Resistance** - Key price levels

## Advanced Usage

### Custom Trading Strategy

Modify `config.yaml` to match your strategy:

```yaml
trading:
  max_trade_amount: 500.0    # Lower risk
  stop_loss_pct: 1.5         # Tighter stops
  take_profit_pct: 3.0       # Conservative targets
  risk_tolerance: low        # Conservative mode
```

### Multiple Configs

Create different config files for different strategies:

```bash
python main.py --config scalping.yaml  # Quick trades
python main.py --config swing.yaml     # Longer holds
```

## Troubleshooting

**No AI insights:**
- Check if API key is set in `.env`
- Tool will work with fallback logic if no key is provided

**No market data:**
- Check internet connection
- Binance API might be rate-limited (tool has rate limiting built-in)

**Missing dependencies:**
```bash
pip install --upgrade -r requirements.txt
```

## Disclaimer

⚠️ **This tool is for educational and informational purposes only.** 

- Not financial advice
- Cryptocurrency trading carries significant risk
- Past performance doesn't guarantee future results
- Always do your own research (DYOR)
- Never invest more than you can afford to lose

## License

MIT License - feel free to modify and use as you wish.

## Contributing

Suggestions and improvements welcome! This is a starting point for building your own trading insights system.
