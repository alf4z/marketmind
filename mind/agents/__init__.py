import os
import json
from groq import Groq  

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def llm(prompt: str):
    """Shared LLM client used by all agents."""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=500,
    )
    return response.choices[0].message

def safe_parse_json(text: str) -> dict:
    """Safely parse JSON from LLM output, stripping markdown fences if present."""
    try:
        clean = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(clean)
    except Exception:
        return {"signal": "NEUTRAL", "confidence": 0.0, "summary": "Parse error"}