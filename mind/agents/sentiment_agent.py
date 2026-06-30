# agents/sentiment_agent.py
"""
Sentiment Agent — pulls recent headlines via NewsAPI and asks the LLM
to rate overall sentiment toward the ticker.
"""

import os
from datetime import datetime, timedelta

from newsapi import NewsApiClient

from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

CRYPTO_NAMES = {
    "BTC": "Bitcoin",
    "ETH": "Ethereum",
    "SOL": "Solana",
    "XRP": "Ripple",
    "ADA": "Cardano",
    "DOGE": "Dogecoin",
    "BNB": "Binance Coin",
    "AVAX": "Avalanche",
    "DOT": "Polkadot",
    "MATIC": "Polygon",
}


def sentiment_agent(state: MarketMindState) -> dict:
    ticker, asset_type = state["ticker"], state["asset_type"]

    try:
        newsapi = NewsApiClient(api_key=os.getenv("NEWS_API_KEY"))

        # Full name gets better recall on the free tier than the raw ticker
        query = CRYPTO_NAMES.get(ticker, ticker) if asset_type == "crypto" else ticker

        # 3-day window since the free tier has roughly a 24h publication delay
        from_date = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

        response = newsapi.get_everything(
            q=query,
            from_param=from_date,
            language="en",
            sort_by="relevancy",
            page_size=10,
        )

        articles = response.get("articles", [])
        headlines = [a["title"] for a in articles if a.get("title")][:10]

        if not headlines:
            return {
                "agent_signals": [
                    AgentSignal(
                        agent="sentiment",
                        signal="NEUTRAL",
                        confidence=0.0,
                        summary="No recent news found",
                        raw_data={"headlines": []},
                    )
                ]
            }

        headlines_text = "\n".join(f"- {h}" for h in headlines)

        prompt = f"""You are a market sentiment analyst. Rate sentiment from these
headlines about {ticker}:
{headlines_text}

Respond ONLY with JSON, no markdown fences:
{{"signal": "BULLISH" | "BEARISH" | "NEUTRAL", "confidence": 0.0-1.0, "summary": "one sentence"}}"""

        result = safe_parse_json(llm(prompt).content)
        if isinstance(result, list):
            result = result[0]

        return {
            "agent_signals": [
                AgentSignal(
                    agent="sentiment",
                    signal=result.get("signal", "NEUTRAL"),
                    confidence=float(result.get("confidence", 0.0)),
                    summary=result.get("summary", ""),
                    raw_data={"headlines": headlines},
                )
            ]
        }

    except Exception as e:
        return {
            "agent_signals": [
                AgentSignal(
                    agent="sentiment",
                    signal="NEUTRAL",
                    confidence=0.0,
                    summary=f"Sentiment agent error: {e}",
                    raw_data={},
                )
            ]
        }
