import yfinance as yf
import talib as ta
from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal
import json
import pandas as pd

def price_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]
    asset_type = state["asset_type"]

    try:
        symbol = f"{ticker}-USD" if asset_type == "crypto" else ticker
        df = yf.download(symbol, period="3mo", interval="1d", progress=False)

        if df.empty:
            raise ValueError(f"No price data found for {ticker}")

        # yfinance sometimes returns MultiIndex columns even for a single ticker
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        close = df["Close"]

        # RSI
        df["RSI"] = ta.RSI(close, timeperiod=14)

        # MACD — talib returns 3 separate arrays, not a DataFrame
        macd_line, macd_signal, macd_hist = ta.MACD(
            close, fastperiod=12, slowperiod=26, signalperiod=9
        )
        df["MACD_12_26_9"] = macd_line
        df["MACDs_12_26_9"] = macd_signal
        df["MACDh_12_26_9"] = macd_hist

        latest = df.iloc[-1]

        raw_data = {
            "current_price": round(float(latest["Close"]), 2),
            "rsi": round(float(latest["RSI"]), 1) if not pd.isna(latest["RSI"]) else None,
            "macd": round(float(latest["MACD_12_26_9"]), 4) if not pd.isna(latest["MACD_12_26_9"]) else None,
            "macd_signal": round(float(latest["MACDs_12_26_9"]), 4) if not pd.isna(latest["MACDs_12_26_9"]) else None,
            "price_change_5d": round(((float(latest["Close"]) / float(df.iloc[-5]["Close"])) - 1) * 100, 2),
            "volume_ratio": round(float(latest["Volume"]) / float(df["Volume"].mean()), 2),
        }

        prompt = f"""You are a technical analysis expert. Analyze this price data for {ticker}:
        {json.dumps(raw_data, indent=2)}

Return ONLY valid JSON with exactly these fields, no other text:
{{"signal": "BULLISH" or "BEARISH" or "NEUTRAL", "confidence": 0.0 to 1.0, "summary": "one sentence under 20 words"}}"""

        result_raw = llm(prompt)
        result = safe_parse_json(result_raw.content)

        return {"agent_signals": [AgentSignal(
            agent="price",
            signal=result["signal"],
            confidence=float(result["confidence"]),
            summary=result["summary"],
            raw_data=raw_data
        )]}

    except Exception as e:
        return {"agent_signals": [AgentSignal(
            agent="price", signal="NEUTRAL", confidence=0.0,
            summary=f"Price agent error: {str(e)[:60]}", raw_data={}
        )]}