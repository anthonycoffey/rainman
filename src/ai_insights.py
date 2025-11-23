"""AI-powered insights generation using LLM"""

from dataclasses import dataclass
from typing import Optional
import json
import os


@dataclass
class AIInsights:
    """Container for AI-generated insights"""
    summary: str
    reasoning: str
    recommendation: str
    confidence: float
    entry_points: list[float]
    stop_loss: float
    take_profit: list[float]
    risk_assessment: str
    timeframe_suggestion: str


class AIInsightGenerator:
    """Generates trading insights using AI"""
    
    def __init__(self, config):
        self.config = config
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the AI client based on configuration"""
        provider = self.config.ai_provider.lower()
        
        if provider == "openai":
            import openai
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("⚠️  OPENAI_API_KEY not set - AI insights will use fallback logic")
                return
            self.client = openai.OpenAI(api_key=api_key)
        elif provider == "anthropic":
            import anthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                print("⚠️  ANTHROPIC_API_KEY not set - AI insights will use fallback logic")
                return
            self.client = anthropic.Anthropic(api_key=api_key)
        else:
            print(f"⚠️  Provider '{provider}' not supported - using fallback logic")
    
    async def generate(self, pair: str, market_data, technical_signals) -> AIInsights:
        """
        Generate AI-powered trading insights
        
        Args:
            pair: Trading pair
            market_data: MarketData object
            technical_signals: TechnicalSignals object
        
        Returns:
            AIInsights with recommendations
        """
        # Prepare context for AI
        context = self._prepare_context(pair, market_data, technical_signals)
        
        if self.client:
            return await self._generate_with_llm(context, market_data, technical_signals)
        else:
            return self._generate_fallback(market_data, technical_signals)
    
    def _prepare_context(self, pair: str, market_data, technical_signals) -> str:
        """Prepare context string for LLM"""
        context_parts = [
            f"Trading Pair: {pair}",
            f"Current Price: ${market_data.current_price:.2f}",
            f"24h Change: {market_data.price_change_24h:.2f}%",
            f"24h Volume: ${market_data.volume_24h:,.0f}",
            f"24h High: ${market_data.high_24h:.2f}",
            f"24h Low: ${market_data.low_24h:.2f}",
            f"\nTechnical Analysis:",
            f"Overall Signal: {technical_signals.signal}",
            f"Overall Score: {technical_signals.overall_score:.2f}",
            f"\nKey Levels:",
        ]
        
        for level, price in technical_signals.key_levels.items():
            context_parts.append(f"  {level}: ${price:.2f}")
        
        context_parts.append("\nTimeframe Analysis:")
        for tf, signals in technical_signals.timeframe_signals.items():
            context_parts.append(f"\n{tf}:")
            context_parts.append(f"  RSI: {signals['rsi']:.1f}")
            context_parts.append(f"  MACD Histogram: {signals['macd_histogram']:.4f}")
            context_parts.append(f"  BB Position: {signals['bb_position']:.2f}")
            context_parts.append(f"  Volume Ratio: {signals['volume_ratio']:.2f}x")
        
        return "\n".join(context_parts)
    
    async def _generate_with_llm(self, context: str, market_data, technical_signals) -> AIInsights:
        """Generate insights using LLM"""
        prompt = f"""You are an expert crypto day trader. Analyze the following market data and technical indicators, then provide actionable trading insights.

{context}

Configuration:
- Max Trade Amount: ${self.config.max_trade_amount}
- Risk Tolerance: {self.config.risk_tolerance}
- Stop Loss: {self.config.stop_loss_pct}%
- Take Profit: {self.config.take_profit_pct}%

Provide a comprehensive analysis in JSON format with the following structure:
{{
    "summary": "Brief 2-3 sentence market summary",
    "reasoning": "Detailed explanation of technical signals and market conditions",
    "recommendation": "Clear BUY/SELL/HOLD recommendation with rationale",
    "confidence": 0.0-1.0,
    "entry_points": [price1, price2],
    "stop_loss": price,
    "take_profit": [target1, target2],
    "risk_assessment": "LOW/MEDIUM/HIGH with explanation",
    "timeframe_suggestion": "Best timeframe for this trade (e.g., '15m scalp', '4h swing')"
}}

Be specific with prices and percentages. Consider the current technical signals and risk parameters."""

        try:
            if self.config.ai_provider.lower() == "openai":
                response = self.client.chat.completions.create(
                    model=self.config.ai_model,
                    messages=[
                        {"role": "system", "content": "You are an expert crypto day trader providing actionable insights."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.config.ai_temperature,
                    max_tokens=self.config.ai_max_tokens,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
            else:  # anthropic
                response = self.client.messages.create(
                    model=self.config.ai_model,
                    max_tokens=self.config.ai_max_tokens,
                    temperature=self.config.ai_temperature,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                result = json.loads(response.content[0].text)
            
            return AIInsights(**result)
        
        except Exception as e:
            print(f"⚠️  AI generation failed: {e}, using fallback")
            return self._generate_fallback(market_data, technical_signals)
    
    def _generate_fallback(self, market_data, technical_signals) -> AIInsights:
        """Generate basic insights without AI"""
        current_price = market_data.current_price
        signal = technical_signals.signal
        score = technical_signals.overall_score
        
        # Calculate entry, stop loss, and take profit
        if score > 0:  # Bullish
            entry_points = [
                current_price * 0.99,  # Slight dip entry
                current_price * 0.97,  # Better entry on pullback
            ]
            stop_loss = current_price * (1 - self.config.stop_loss_pct / 100)
            take_profit = [
                current_price * (1 + self.config.take_profit_pct / 100),
                current_price * (1 + self.config.take_profit_pct * 1.5 / 100),
            ]
            recommendation = f"{signal} - Consider entering on pullbacks"
        else:  # Bearish or neutral
            entry_points = [current_price * 1.01, current_price * 1.03]
            stop_loss = current_price * (1 + self.config.stop_loss_pct / 100)
            take_profit = [
                current_price * (1 - self.config.take_profit_pct / 100),
                current_price * (1 - self.config.take_profit_pct * 1.5 / 100),
            ]
            recommendation = f"{signal} - Wait for better entry or avoid"
        
        # Risk assessment
        if abs(score) > 0.7:
            confidence = 0.8
            risk = "MEDIUM"
        elif abs(score) > 0.4:
            confidence = 0.6
            risk = "MEDIUM"
        else:
            confidence = 0.4
            risk = "HIGH"
        
        # Summary
        rsi = technical_signals.timeframe_signals[list(technical_signals.timeframe_signals.keys())[0]]['rsi']
        summary = f"{market_data.pair} showing {signal} signal. RSI at {rsi:.1f}, price ${current_price:.2f}."
        
        reasoning = f"Technical analysis shows {signal} with score {score:.2f}. "
        if rsi < 30:
            reasoning += "RSI indicates oversold conditions. "
        elif rsi > 70:
            reasoning += "RSI indicates overbought conditions. "
        
        return AIInsights(
            summary=summary,
            reasoning=reasoning,
            recommendation=recommendation,
            confidence=confidence,
            entry_points=entry_points,
            stop_loss=stop_loss,
            take_profit=take_profit,
            risk_assessment=risk,
            timeframe_suggestion="15m-1h for day trading",
        )
