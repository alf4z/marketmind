# agents/risk_agent.py
"""
Risk Agent — computes annualized volatility and max drawdown from price
history, pulls the VIX as a market-wide fear gauge, then asks the LLM
to translate that into a BULLISH/BEARISH/NEUTRAL risk read.

Note: for this agent, "BULLISH" means risk conditions are favorable
(low vol / low fear), and "BEARISH" means risk conditions are elevated.
"""

import yfinance as yf
import numpy as np

from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal


def risk_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]
    asset_type = state["asset_type"]

    try:
        symbol = f"{ticker}-USD" if asset_type == "crypto" else ticker
        df = yf.download(symbol, period="3mo", interval="1d", progress=False)


        if df is None or df.empty:
            raise ValueError(f"No price data returned for {symbol}")

        close = df["Close"].squeeze()

        returns = close.pct_change().dropna()
        vol_30d = round(returns.std() * np.sqrt(252) * 100, 1)
        max_dd = round(((close / close.cummax()) - 1).min() * 100, 1)

        vix_df = yf.download("^VIX", period="5d", interval="1d", progress=False)
        vix = round(vix_df["Close"].squeeze().iloc[-1], 1) if vix_df is not None and not vix_df.empty else None
        raw_data = {
            "annualized_volatility_pct": vol_30d,
            "max_drawdown_pct": max_dd,
            "vix": vix,
            "risk_level": "HIGH" if vol_30d > 50 else "MEDIUM" if vol_30d > 25 else "LOW",
        }

        prompt = f"""You are a risk manager. Assess current risk conditions for {ticker}:
{raw_data}

Higher volatility, deeper drawdowns, and an elevated VIX (>20) mean elevated
risk. Respond ONLY with JSON, no markdown fences:
{{"signal": "BULLISH" | "BEARISH" | "NEUTRAL", "confidence": 0.0-1.0, "summary": "one sentence"}}
(BULLISH = favorable/low-risk conditions, BEARISH = elevated risk, NEUTRAL = moderate)"""

        result = safe_parse_json(llm(prompt).content)

        return {
            "agent_signals": [
                AgentSignal(
                    agent="risk",
                    signal=result.get("signal", "NEUTRAL"),
                    confidence=float(result.get("confidence", 0.0)),
                    summary=result.get("summary", ""),
                    raw_data=raw_data,
                )
            ]
        }

    except Exception as e:
        return {
            "agent_signals": [
                AgentSignal(
                    agent="risk",
                    signal="NEUTRAL",
                    confidence=0.0,
                    summary=f"Risk agent error: {e}",
                    raw_data={},
                )
            ]
        }
