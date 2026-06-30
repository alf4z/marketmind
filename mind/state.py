from typing import TypedDict, List , Optional , Annotated
from dataclasses import dataclass
import operator

@dataclass
class AgentSignal:
    agent:str
    signal:str
    confidence: float
    summary : str
    raw_data: dict

class MarketMindState(TypedDict):
    ticker: str
    asset_type: str
    agent_signals: Annotated[List[AgentSignal], operator.add]
    final_verdict: Optional[str]
    final_confidence: Optional[float]
    final_reasoning: Optional[str]

