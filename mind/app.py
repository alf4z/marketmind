# app.py
"""
MarketMind Streamlit dashboard — FlowMail-inspired light SaaS aesthetic.
Indigo/violet accents · clean white cards · soft shadows · modern typography.
"""

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from graph import graph  # noqa: E402

st.set_page_config(page_title="MarketMind", page_icon="MM", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #f4f5f7 !important;
    color: #1a1d23 !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stHeader"]  { background: transparent !important; }
[data-testid="stToolbar"] { display: none; }
.main .block-container { padding: 2rem 2.5rem 4rem !important; max-width: 1280px; }

.mm-topbar {
    display: flex; align-items: center; justify-content: space-between;
    background: #ffffff; border-bottom: 1px solid #e8eaed;
    padding: 0.85rem 2rem; margin: -2rem -2.5rem 2rem;
}
.mm-brand { display: flex; align-items: center; gap: 10px; }
.mm-brand-icon {
    width: 36px; height: 36px; background: #5b4cf5;
    border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 18px;
}
.mm-brand-name { font-size: 1.1rem; font-weight: 700; color: #1a1d23; letter-spacing: -0.3px; }
.mm-nav-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: #5b4cf5; color: #ffffff; font-size: 0.8rem;
    font-weight: 600; padding: 7px 16px; border-radius: 8px;
}

.mm-welcome-row {
    display: flex; align-items: flex-start; justify-content: space-between;
    margin-bottom: 1.5rem; flex-wrap: wrap; gap: 1rem;
}
.mm-welcome-title { font-size: 1.55rem; font-weight: 700; color: #1a1d23; letter-spacing: -0.4px; margin: 0 0 3px; }
.mm-welcome-sub   { font-size: 0.85rem; color: #6b7280; margin: 0; }
.mm-cta-row { display: flex; gap: 10px; align-items: center; }
.mm-btn-outline {
    display: inline-flex; align-items: center; gap: 6px;
    background: #fff; border: 1px solid #d1d5db; color: #374151;
    font-size: 0.82rem; font-weight: 600; padding: 8px 18px; border-radius: 8px; cursor: pointer;
}
.mm-btn-primary {
    display: inline-flex; align-items: center; gap: 6px;
    background: #5b4cf5; border: none; color: #fff;
    font-size: 0.82rem; font-weight: 600; padding: 8px 18px; border-radius: 8px; cursor: pointer;
}

.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 1.5rem; }
.stat-card {
    background: #ffffff; border: 1px solid #e8eaed; border-radius: 12px;
    padding: 1.1rem 1.25rem; box-shadow: 0 1px 4px rgba(0,0,0,.04);
}
.stat-card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.stat-card-label  { font-size: 0.78rem; color: #6b7280; font-weight: 500; }
.stat-card-value  { font-size: 1.7rem; font-weight: 700; color: #1a1d23; letter-spacing: -0.5px; line-height: 1.1; }

.stat-badge-pos { display:inline-flex;align-items:center;gap:3px;background:#ecfdf5;color:#059669;font-size:0.72rem;font-weight:600;padding:3px 8px;border-radius:6px; }
.stat-badge-neg { display:inline-flex;align-items:center;gap:3px;background:#fef2f2;color:#dc2626;font-size:0.72rem;font-weight:600;padding:3px 8px;border-radius:6px; }
.stat-badge-neu { display:inline-flex;align-items:center;gap:3px;background:#fefce8;color:#ca8a04;font-size:0.72rem;font-weight:600;padding:3px 8px;border-radius:6px; }

.verdict-wrap {
    background: #ffffff; border: 1px solid #e8eaed; border-radius: 14px;
    padding: 1.6rem 2rem; box-shadow: 0 1px 4px rgba(0,0,0,.04);
    display: flex; align-items: center; gap: 3rem; flex-wrap: wrap;
    margin-bottom: 1.25rem; position: relative; overflow: hidden;
}
.verdict-stripe { position:absolute;left:0;top:0;bottom:0;width:5px;border-radius:14px 0 0 14px; }
.verdict-stripe-buy  { background: #10b981; }
.verdict-stripe-sell { background: #ef4444; }
.verdict-stripe-hold { background: #f59e0b; }
.verdict-label-sm { font-size:0.7rem;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:4px; }
.verdict-value-buy  { font-size:2.8rem;font-weight:800;color:#059669;letter-spacing:-1px;line-height:1; }
.verdict-value-sell { font-size:2.8rem;font-weight:800;color:#dc2626;letter-spacing:-1px;line-height:1; }
.verdict-value-hold { font-size:2.8rem;font-weight:800;color:#d97706;letter-spacing:-1px;line-height:1; }

.conf-circle {
    width:78px;height:78px;border-radius:50%;border:3px solid #5b4cf5;
    display:flex;align-items:center;justify-content:center;flex-direction:column;
}
.conf-circle-pct { font-size:1.3rem;font-weight:700;color:#5b4cf5;line-height:1; }
.conf-circle-lbl { font-size:0.6rem;color:#9ca3af;font-weight:500;letter-spacing:0.06em;text-transform:uppercase; }

.ticker-chip { background:#f5f3ff;border:1px solid #ddd6fe;border-radius:10px;padding:0.6rem 1.1rem;display:inline-block; }
.ticker-chip-val  { font-size:1.5rem;font-weight:800;color:#5b4cf5;letter-spacing:-0.5px; }
.ticker-chip-type { font-size:0.68rem;color:#a78bfa;font-weight:600;text-transform:uppercase;letter-spacing:0.08em; }

.mm-reasoning {
    background:#f5f3ff;border:1px solid #ddd6fe;border-left:4px solid #5b4cf5;
    border-radius:10px;padding:0.9rem 1.1rem;font-size:0.84rem;
    color:#4c4982;line-height:1.65;margin-bottom:1.25rem;
}

.mm-section-heading {
    font-size:0.7rem;font-weight:700;color:#9ca3af;text-transform:uppercase;
    letter-spacing:0.12em;margin:1.5rem 0 0.75rem;
    display:flex;align-items:center;gap:10px;
}
.mm-section-heading::after { content:'';flex:1;height:1px;background:#e8eaed; }

.agent-grid { display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:1.25rem; }
.agent-card {
    background:#ffffff;border:1px solid #e8eaed;border-radius:12px;
    padding:1rem 1rem 0.9rem;box-shadow:0 1px 3px rgba(0,0,0,.04);
    transition:border-color .15s,box-shadow .15s;
}
.agent-card:hover { border-color:#c4b5fd;box-shadow:0 2px 10px rgba(91,76,245,.08); }
.agent-card-name { font-size:0.7rem;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px; }
.agent-signal-row { display:flex;align-items:center;gap:7px;margin-bottom:5px; }
.agent-signal-text { font-size:0.95rem;font-weight:700;color:#1a1d23; }
.agent-conf { font-size:0.73rem;color:#9ca3af;margin-bottom:8px; }
.conf-track { height:5px;background:#f3f4f6;border-radius:99px;overflow:hidden; }
.conf-fill-bull { height:100%;background:#10b981;border-radius:99px; }
.conf-fill-bear { height:100%;background:#ef4444;border-radius:99px; }
.conf-fill-neu  { height:100%;background:#f59e0b;border-radius:99px; }

[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] > div > div {
    background: #ffffff !important; border: 1px solid #d1d5db !important;
    border-radius: 9px !important; color: #1a1d23 !important;
    font-family: 'Inter', sans-serif !important; font-size: 0.9rem !important;
    font-weight: 500 !important; padding: 0.55rem 1rem !important;
    box-shadow: 0 1px 2px rgba(0,0,0,.04) !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #5b4cf5 !important;
    box-shadow: 0 0 0 3px rgba(91,76,245,.1) !important;
}
[data-testid="stTextInput"] label,
[data-testid="stSelectbox"] label {
    color: #6b7280 !important; font-size: 0.75rem !important;
    font-weight: 600 !important; text-transform: uppercase !important;
    letter-spacing: 0.07em !important; font-family: 'Inter', sans-serif !important;
}

[data-testid="stButton"] > button {
    background: #5b4cf5 !important; color: #ffffff !important;
    font-family: 'Inter', sans-serif !important; font-weight: 600 !important;
    font-size: 0.87rem !important; border: none !important;
    border-radius: 9px !important; padding: 0.58rem 1.8rem !important;
    margin-top: 1.55rem; box-shadow: 0 2px 8px rgba(91,76,245,.3) !important;
    transition: background .15s, box-shadow .15s, transform .1s;
}
[data-testid="stButton"] > button:hover {
    background: #4a3de0 !important;
    box-shadow: 0 4px 14px rgba(91,76,245,.4) !important;
    transform: translateY(-1px);
}

[data-testid="stExpander"] {
    background: #ffffff !important; border: 1px solid #e8eaed !important;
    border-radius: 10px !important; margin-bottom: 6px !important;
    box-shadow: 0 1px 3px rgba(0,0,0,.03) !important;
}
[data-testid="stExpander"] summary {
    color: #374151 !important; font-family: 'Inter', sans-serif !important;
    font-size: 0.82rem !important; font-weight: 600 !important; padding: 0.8rem 1rem !important;
}
[data-testid="stExpander"] summary:hover { color: #5b4cf5 !important; }
[data-testid="stExpanderDetails"] {
    padding: 0.4rem 1rem 1rem !important; font-size: 0.84rem !important;
    color: #6b7280 !important; line-height: 1.65 !important;
}

[data-testid="stSpinner"] { color: #5b4cf5 !important; }

.mm-placeholder { text-align:center;padding:5rem 2rem;color:#9ca3af;font-size:0.9rem;line-height:1.9; }
.mm-placeholder-icon {
    width:56px;height:56px;background:#f5f3ff;border-radius:16px;
    display:flex;align-items:center;justify-content:center;font-size:26px;
    margin:0 auto 1.25rem;border:1px solid #ddd6fe;
}
.mm-placeholder strong { color:#5b4cf5; }
</style>
""", unsafe_allow_html=True)

# ── Top bar ──────────────────────────────────────────────────────────────────
def get_svg(path):
    with open(path, "r") as f:
        return f.read()

logo_svg = get_svg("assets/logo.svg")

st.markdown(f"""
<div class="mm-topbar">
    <div class="mm-brand">
        <div class="mm-brand-icon">{logo_svg}</div>
        <span class="mm-brand-name">MarketMind</span>
    </div>
    <div class="mm-nav-pill">✦ AI Analyst</div>
</div>
""", unsafe_allow_html=True)
# ── Welcome row ──────────────────────────────────────────────────────────────
st.markdown("""
<div class="mm-welcome-row">
    <div>
        <p class="mm-welcome-title">Welcome back!</p>
        <p class="mm-welcome-sub">Here's your market intelligence dashboard. Run a parallel agent analysis below.</p>
    </div>
    <div class="mm-cta-row">
        <span class="mm-btn-outline">📋 Reports</span>
        <span class="mm-btn-primary">+ New Analysis</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Input row ────────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([3, 2, 1])
with col1:
    ticker = st.text_input("Ticker symbol", value="BTC", placeholder="BTC, ETH, AAPL…").strip().upper()
with col2:
    asset_type = st.selectbox("Asset type", ["crypto", "stock"])
with col3:
    analyze = st.button("⚡ Analyze", type="primary", use_container_width=True)

# ── Main logic ───────────────────────────────────────────────────────────────
if analyze:
    if not ticker:
        st.error("Please enter a ticker symbol.")
    else:
        with st.spinner(f"Running parallel agents on {ticker}…"):
            result = graph.invoke(
                {"ticker": ticker, "asset_type": asset_type, "agent_signals": []}
            )

        verdict    = result.get("final_verdict", "HOLD")
        confidence = result.get("final_confidence", 0.0)
        reasoning  = result.get("final_reasoning", "")
        signals    = result.get("agent_signals", [])

        v_lower  = verdict.lower()
        conf_pct = int(confidence * 100)

        sig_conf_cls = {
            "BULLISH": ("conf-fill-bull", "🟢"),
            "BEARISH": ("conf-fill-bear", "🔴"),
            "NEUTRAL": ("conf-fill-neu",  "🟡"),
        }
        sig_badge_cls = {
            "BULLISH": "stat-badge-pos",
            "BEARISH": "stat-badge-neg",
            "NEUTRAL": "stat-badge-neu",
        }

        bull_count = sum(1 for s in signals if s.signal == "BULLISH")
        bear_count = sum(1 for s in signals if s.signal == "BEARISH")

        verdict_badge = "stat-badge-pos" if verdict == "BUY" else "stat-badge-neg" if verdict == "SELL" else "stat-badge-neu"

        # ── Stat cards ──
        st.markdown(f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="stat-card-header">
                    <span class="stat-card-label">Verdict</span>
                    <span class="{verdict_badge}">{verdict}</span>
                </div>
                <div class="stat-card-value">{ticker}</div>
            </div>
            <div class="stat-card">
                <div class="stat-card-header">
                    <span class="stat-card-label">Confidence</span>
                    <span class="stat-badge-pos">{conf_pct}%</span>
                </div>
                <div class="stat-card-value">{conf_pct}%</div>
            </div>
            <div class="stat-card">
                <div class="stat-card-header">
                    <span class="stat-card-label">Bullish signals</span>
                    <span class="stat-badge-pos">🟢 {bull_count}</span>
                </div>
                <div class="stat-card-value">{bull_count} / {len(signals)}</div>
            </div>
            <div class="stat-card">
                <div class="stat-card-header">
                    <span class="stat-card-label">Bearish signals</span>
                    <span class="stat-badge-neg">🔴 {bear_count}</span>
                </div>
                <div class="stat-card-value">{bear_count} / {len(signals)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Verdict card ──
        stripe_cls = {"buy": "verdict-stripe-buy", "sell": "verdict-stripe-sell"}.get(v_lower, "verdict-stripe-hold")
        val_cls    = {"buy": "verdict-value-buy",  "sell": "verdict-value-sell"}.get(v_lower,  "verdict-value-hold")

        st.markdown(f"""
        <div class="verdict-wrap">
            <div class="verdict-stripe {stripe_cls}"></div>
            <div>
                <div class="verdict-label-sm">Final verdict</div>
                <div class="{val_cls}">{verdict}</div>
            </div>
            <div class="conf-circle">
                <span class="conf-circle-pct">{conf_pct}%</span>
                <span class="conf-circle-lbl">conf.</span>
            </div>
            <div class="ticker-chip">
                <div class="ticker-chip-val">{ticker}</div>
                <div class="ticker-chip-type">{asset_type}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if reasoning:
            st.markdown(f'<div class="mm-reasoning">💡 {reasoning}</div>', unsafe_allow_html=True)

        # ── Per-agent cards ──
        if signals:
            st.markdown('<div class="mm-section-heading">Per-agent breakdown</div>', unsafe_allow_html=True)

            agent_html = '<div class="agent-grid">'
            for sig in signals:
                fill_cls, emoji = sig_conf_cls.get(sig.signal, ("conf-fill-neu", "🟡"))
                conf_w = int(sig.confidence * 100)
                agent_html += f"""
                <div class="agent-card">
                    <div class="agent-card-name">{sig.agent}</div>
                    <div class="agent-signal-row">
                        <span>{emoji}</span>
                        <span class="agent-signal-text">{sig.signal}</span>
                    </div>
                    <div class="agent-conf">{conf_w}% confidence</div>
                    <div class="conf-track">
                        <div class="{fill_cls}" style="width:{conf_w}%;"></div>
                    </div>
                </div>"""
            agent_html += "</div>"
            st.markdown(agent_html, unsafe_allow_html=True)

            st.markdown('<div class="mm-section-heading">Agent details</div>', unsafe_allow_html=True)
            for sig in signals:
                _, emoji = sig_conf_cls.get(sig.signal, ("conf-fill-neu", "🟡"))
                with st.expander(f"{emoji}  {sig.agent.title()} Agent — {sig.signal}"):
                    st.write(sig.summary)
                    if sig.raw_data:
                        st.json(sig.raw_data)

else:
    st.markdown("""
    <div class="mm-placeholder">
        <div class="mm-placeholder-icon">📡</div>
        Enter a ticker above and click <strong>⚡ Analyze</strong><br>
        to fire all five agents in parallel and get a synthesized<br>
        <strong>BUY / HOLD / SELL</strong> verdict with confidence scoring.
    </div>
    """, unsafe_allow_html=True)