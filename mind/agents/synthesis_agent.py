# agents/synthesis_agent.py
"""
Synthesis Agent — the fan-in node. Runs only after all five specialist
agents have completed (LangGraph waits for every parallel edge into this
node), reads the merged `agent_signals` list, and asks the LLM to act as
a senior portfolio manager producing a single BUY/HOLD/SELL verdict.
"""

from agents import llm, safe_parse_json
from state import MarketMindState


def synthesis_agent(state: MarketMindState) -> dict:
    ticker = state["ticker"]
    signals = state["agent_signals"]

    signal_summary = "\n".join(
        f"- {s.agent.upper()} Agent: {s.signal} ({s.confidence:.0%}) — {s.summary}"
        for s in signals
    )

    prompt = f"""You are a senior portfolio manager making a final call on {ticker}.

Signals from your five specialist analysts:
{signal_summary}

Weigh all five signals together. Macro and risk headwinds can offset bullish
technicals/sentiment, and vice versa. Return ONLY JSON, no markdown fences:
{{"verdict": "BUY" | "HOLD" | "SELL", "confidence": 0.0-1.0, "reasoning": "1-2 sentences"}}"""

    result = safe_parse_json(llm(prompt).content)
    

    return {
        "final_verdict": result.get("verdict", "HOLD"),
        "final_confidence": float(result.get("confidence", 0.5)),
        "final_reasoning": result.get("reasoning", ""),
    }
