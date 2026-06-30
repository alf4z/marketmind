# agents/onchain_agent.py
"""
On-Chain Agent — for crypto, pulls market structure data from CoinGecko
(market cap rank, volume/mcap ratio, ATH distance). For stocks, pulls the
closest equivalents from yfinance (volume ratio, short interest, beta).
"""

from pycoingecko import CoinGeckoAPI
import yfinance as yf

from agents import llm, safe_parse_json
from state import MarketMindState, AgentSignal

COINGECKO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "XRP": "ripple",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "BNB": "binancecoin",
    "AVAX": "avalanche-2",
    "DOT": "polkadot",
    "MATIC": "matic-network",
}


def onchain_agent(state: MarketMindState) -> dict:
    ticker, asset_type = state["ticker"], state["asset_type"]

    try:
        if asset_type == "crypto":
            coin_id = COINGECKO_IDS.get(ticker, ticker.lower())
            cg = CoinGeckoAPI()
            data = cg.get_coin_by_id(
                coin_id, localization=False, market_data=True,
                community_data=False, developer_data=False,
            )
            market_data = data.get("market_data", {})
            raw_data = {
                "market_cap_rank": data.get("market_cap_rank"),
                "price_change_24h_pct": round(market_data.get("price_change_percentage_24h", 0.0), 2),
                "price_change_7d_pct": round(market_data.get("price_change_percentage_7d", 0.0), 2),
                "volume_to_market_cap_ratio": round(
                    (market_data.get("total_volume", {}).get("usd", 0) /
                     market_data.get("market_cap", {}).get("usd", 1)), 4
                ),
                "ath_change_pct": round(market_data.get("ath_change_percentage", {}).get("usd", 0.0), 2),
            }
        else:
            info = yf.Ticker(ticker).info
            avg_volume = info.get("averageVolume") or 1
            raw_data = {
                "volume_ratio": round((info.get("volume", 0) or 0) / avg_volume, 2),
                "market_cap": info.get("marketCap"),
                "short_ratio": info.get("shortRatio"),
                "beta": info.get("beta"),
            }

        prompt = f"""You are an on-chain / market-structure analyst. Analyze this
structural data for {ticker} ({asset_type}):
{raw_data}

Respond ONLY with JSON, no markdown fences:
{{"signal": "BULLISH" | "BEARISH" | "NEUTRAL", "confidence": 0.0-1.0, "summary": "one sentence"}}"""

        result = safe_parse_json(llm(prompt).content)

        return {
            "agent_signals": [
                AgentSignal(
                    agent="onchain",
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
                    agent="onchain",
                    signal="NEUTRAL",
                    confidence=0.0,
                    summary=f"On-chain agent error: {e}",
                    raw_data={},
                )
            ]
        }
