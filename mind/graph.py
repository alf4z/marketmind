# graph.py
"""
Wires the six agents into a LangGraph StateGraph.

Five specialist agents fan out from __start__ and run in parallel; each
has an edge straight into synthesis_agent, so LangGraph automatically
waits for all five to finish (fan-in) before firing synthesis once.
"""

from langgraph.graph import StateGraph, END

from state import MarketMindState
from agents.price_agent import price_agent
from agents.sentiment_agent import sentiment_agent
from agents.onchain_agent import onchain_agent
from agents.macro_agent import macro_agent
from agents.risk_agent import risk_agent
from agents.synthesis_agent import synthesis_agent


def build_graph():
    g = StateGraph(MarketMindState)

    # Add all nodes
    for name, fn in [
        ("price_agent", price_agent),
        ("sentiment_agent", sentiment_agent),
        ("onchain_agent", onchain_agent),
        ("macro_agent", macro_agent),
        ("risk_agent", risk_agent),
        ("synthesis_agent", synthesis_agent),
    ]:
        g.add_node(name, fn)

    # Fan-out: all 5 agents fire in parallel from __start__
    for agent in [
        "price_agent",
        "sentiment_agent",
        "onchain_agent",
        "macro_agent",
        "risk_agent",
    ]:
        g.add_edge("__start__", agent)
        g.add_edge(agent, "synthesis_agent")  # Fan-in

    g.add_edge("synthesis_agent", END)

    return g.compile()


graph = build_graph()
