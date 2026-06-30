# agents/macro_agent.py
"""
Macro Agent — pulls real macroeconomic series from the St. Louis Fed's
free FRED API (DXY, Fed funds rate, CPI, unemployment, 10Y yield) and
asks the LLM to judge whether the macro backdrop favors risk assets.
"""

import os
import requests

from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal


def fetch_fred(series_id: str, api_key: str, limit: int = 5) -> list:
    url = "https://api.stlouisfed.org/fred/series/observations"
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit,
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    # FRED uses '.' for missing data points — filter those out
    return [
        {"date": o["date"], "value": float(o["value"])}
        for o in resp.json().get("observations", [])
        if o.get("value") not in (None, ".")
    ]


def macro_agent(state: MarketMindState) -> dict:
    try:
        fred_key = os.getenv("FRED_API_KEY")
        if not fred_key:
            raise ValueError("FRED_API_KEY not set")

        raw_data = {
            "dxy_recent": fetch_fred("DTWEXBGS", fred_key),    # USD Index
            "fed_funds_rate": fetch_fred("FEDFUNDS", fred_key),  # Fed Rate
            "cpi_yoy": fetch_fred("CPIAUCSL", fred_key),         # Inflation
            "unemployment": fetch_fred("UNRATE", fred_key),      # Unemployment
            "10y_treasury": fetch_fred("DGS10", fred_key),       # 10Y Yield
        }

        prompt = f"""You are a macro strategist. Given this recent US macro data
(most recent observation first): {raw_data}

Rising DXY, hawkish Fed (high/rising fed funds rate), sticky high CPI, and
rising 10Y yields are generally BEARISH for risk assets (stocks/crypto).
Falling rates, cooling inflation, and a softening dollar are generally BULLISH.

Respond ONLY with JSON, no markdown fences:
{{"signal": "BULLISH" | "BEARISH" | "NEUTRAL", "confidence": 0.0-1.0, "summary": "one sentence"}}"""

        result = safe_parse_json(llm(prompt).content)

        return {
            "agent_signals": [
                AgentSignal(
                    agent="macro",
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
                    agent="macro",
                    signal="NEUTRAL",
                    confidence=0.0,
                    summary=f"Macro agent error: {e}",
                    raw_data={},
                )
            ]
        }
