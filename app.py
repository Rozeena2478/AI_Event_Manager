"""Streamlit Command-Centre Dashboard for AI Event Manager – 15-Day Crisis Simulation."""

import html
import os
import sys
import time
from typing import Optional

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Ensure local module imports work regardless of current working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import SEVERITY_COLORS, SimulationConfig, format_inr
from engine import RoundLog, SimulationEngine
from evaluator import evaluate_simulation

st.set_page_config(
    page_title="AI Event Manager – Crisis Command Centre",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --bg-navy: #060b16;
    --bg-card: #0d1526;
    --bg-card-elevated: #121d33;
    --border-subtle: rgba(56, 189, 248, 0.16);
    --electric-blue: #38bdf8;
    --violet-accent: #8b5cf6;
    --green-ok: #10b981;
    --amber-warn: #f59e0b;
    --red-crit: #ef4444;
    --text-primary: #f1f5f9;
    --text-muted: #94a3b8;
}

.stApp {
    background: radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.08), transparent 36%),
                radial-gradient(circle at 88% 14%, rgba(139, 92, 246, 0.09), transparent 34%),
                linear-gradient(180deg, #050914 0%, #091020 100%);
    color: var(--text-primary);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #091022 0%, #060b17 100%);
    border-right: 1px solid rgba(56, 189, 248, 0.18);
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
    max-width: 1440px;
}

/* Header Banner */
.cmd-header {
    background: linear-gradient(135deg, rgba(13, 21, 38, 0.96), rgba(20, 29, 53, 0.94));
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 16px;
    padding: 1.35rem 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 12px 35px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(255,255,255,0.04);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.cmd-kicker {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 0.25rem;
}

.cmd-title {
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: 0.03em;
    margin: 0;
    background: linear-gradient(90deg, #f8fafc 0%, #38bdf8 55%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.15;
}

.cmd-subtitle {
    font-size: 0.92rem;
    color: #94a3b8;
    margin-top: 0.35rem;
    font-weight: 500;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.45rem 0.95rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    font-family: 'JetBrains Mono', monospace;
}

/* KPI Cards */
.kpi-card {
    background: linear-gradient(160deg, rgba(15, 23, 42, 0.95), rgba(11, 18, 34, 0.98));
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 14px;
    padding: 1.1rem 1.2rem;
    box-shadow: 0 8px 24px rgba(2, 6, 23, 0.45);
    height: 100%;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #94a3b8;
    margin-bottom: 0.35rem;
}

.kpi-value-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.5rem;
}

.kpi-value {
    font-size: 1.75rem;
    font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
    color: #f8fafc;
}

.kpi-delta {
    font-size: 0.82rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    padding: 0.15rem 0.45rem;
    border-radius: 6px;
}

.progress-track {
    width: 100%;
    height: 8px;
    background: rgba(148, 163, 184, 0.14);
    border-radius: 999px;
    overflow: hidden;
    margin-top: 0.75rem;
}

.progress-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.35s ease;
}

/* Section Panels */
.panel-card {
    background: linear-gradient(165deg, rgba(13, 21, 38, 0.95), rgba(10, 16, 30, 0.98));
    border: 1px solid rgba(56, 189, 248, 0.18);
    border-radius: 14px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 10px 28px rgba(2, 6, 23, 0.42);
    margin-bottom: 1rem;
}

.section-heading {
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: #38bdf8;
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

.crisis-banner {
    border-radius: 12px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.9rem;
}

.action-highlight {
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.13), rgba(139, 92, 246, 0.14));
    border: 1px solid rgba(139, 92, 246, 0.42);
    border-radius: 12px;
    padding: 0.95rem 1.1rem;
    margin: 0.75rem 0;
}

.telemetry-box {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 10px;
    padding: 0.8rem 0.95rem;
    margin-bottom: 0.65rem;
}

.telemetry-label {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #94a3b8;
    margin-bottom: 0.25rem;
}

.telemetry-text {
    font-size: 0.9rem;
    color: #e2e8f0;
    line-height: 1.45;
}

/* Outcome Banners */
.outcome-banner {
    border-radius: 14px;
    padding: 1.25rem 1.5rem;
    margin: 0.85rem 0 1.25rem 0;
    border-width: 1px;
    border-style: solid;
}

/* Button Polish */
div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    border: 1px solid rgba(56, 189, 248, 0.28);
    transition: all 0.15s ease;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def _build_config_from_state() -> SimulationConfig:
    """Create SimulationConfig using user-configured passive daily drains."""
    return SimulationConfig(
        passive_budget_drain=int(st.session_state.get("cfg_budget_drain", 3000)),
        passive_hype_drain=float(st.session_state.get("cfg_hype_drain", 2.0)),
        passive_energy_drain=float(st.session_state.get("cfg_energy_drain", 5.0)),
    )


def _get_seed_from_state() -> Optional[int]:
    """Return optional integer seed when deterministic mode is enabled."""
    if st.session_state.get("cfg_use_seed", False):
        return int(st.session_state.get("cfg_seed", 42))
    return None


def _init_session_state() -> None:
    """Initialize Streamlit session state safely across reruns."""
    if "cfg_budget_drain" not in st.session_state:
        st.session_state.cfg_budget_drain = 3000
    if "cfg_hype_drain" not in st.session_state:
        st.session_state.cfg_hype_drain = 2.0
    if "cfg_energy_drain" not in st.session_state:
        st.session_state.cfg_energy_drain = 5.0
    if "cfg_use_seed" not in st.session_state:
        st.session_state.cfg_use_seed = False
    if "cfg_seed" not in st.session_state:
        st.session_state.cfg_seed = 42
    if "sim_speed" not in st.session_state:
        st.session_state.sim_speed = 0.8
    if "sim_status" not in st.session_state:
        # idle | running | paused | finished
        st.session_state.sim_status = "idle"
    if "sim_mode" not in st.session_state:
        st.session_state.sim_mode = "Full Autonomous"
    if "engine" not in st.session_state:
        st.session_state.engine = SimulationEngine(
            config=_build_config_from_state(),
            seed=_get_seed_from_state(),
        )


_init_session_state()


# --- Callback handlers (run before script body to prevent duplicate steps) ---
def on_start_autonomous() -> None:
    engine: SimulationEngine = st.session_state.engine
    if engine.is_game_over:
        st.session_state.engine = SimulationEngine(
            config=_build_config_from_state(),
            seed=_get_seed_from_state(),
        )
    elif engine.current_round == 0:
        # Apply latest sidebar drain settings before round 1 starts
        st.session_state.engine = SimulationEngine(
            config=_build_config_from_state(),
            seed=_get_seed_from_state(),
        )
    st.session_state.sim_mode = "Full Autonomous"
    st.session_state.sim_status = "running"


def on_pause() -> None:
    if st.session_state.sim_status == "running":
        st.session_state.sim_status = "paused"


def on_resume() -> None:
    engine: SimulationEngine = st.session_state.engine
    if not engine.is_game_over:
        st.session_state.sim_mode = "Full Autonomous"
        st.session_state.sim_status = "running"


def on_reset() -> None:
    st.session_state.engine = SimulationEngine(
        config=_build_config_from_state(),
        seed=_get_seed_from_state(),
    )
    st.session_state.sim_status = "idle"


def on_next_round() -> None:
    engine: SimulationEngine = st.session_state.engine
    if engine.current_round == 0 and st.session_state.sim_status == "idle":
        # Ensure latest configured drains/seed are applied on first manual step
        engine = SimulationEngine(
            config=_build_config_from_state(),
            seed=_get_seed_from_state(),
        )
        st.session_state.engine = engine

    if not engine.is_game_over:
        st.session_state.sim_mode = "Step-by-Step"
        engine.step_round()
        if engine.is_game_over:
            st.session_state.sim_status = "finished"
        else:
            st.session_state.sim_status = "paused"


engine: SimulationEngine = st.session_state.engine
sim_status: str = st.session_state.sim_status

# --- SIDEBAR: SECTION F – SIMULATION CONTROLS & SETTINGS ---
with st.sidebar:
    st.markdown("### ⚡ Simulation Controls")
    st.caption(
        "The AI agent makes all strategic decisions autonomously in both modes."
    )

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.button(
            "▶ Start",
            use_container_width=True,
            type="primary",
            disabled=(sim_status == "running" or engine.is_game_over),
            on_click=on_start_autonomous,
            help="Run the 15-day simulation autonomously.",
        )
    with col_s2:
        st.button(
            "⏸ Pause",
            use_container_width=True,
            disabled=(sim_status != "running"),
            on_click=on_pause,
        )

    col_s3, col_s4 = st.columns(2)
    with col_s3:
        st.button(
            "⏯ Resume",
            use_container_width=True,
            disabled=(sim_status != "paused" or engine.is_game_over),
            on_click=on_resume,
        )
    with col_s4:
        st.button(
            "↺ Reset",
            use_container_width=True,
            on_click=on_reset,
        )

    st.button(
        "⏭ Next Round (Step-by-Step)",
        use_container_width=True,
        disabled=(sim_status == "running" or engine.is_game_over),
        on_click=on_next_round,
        help="Advance exactly one simulated day while the AI autonomously selects and executes one action.",
    )

    st.divider()
    st.markdown("### ⏱ Execution Speed")
    speed_options = {
        "0.3s (Turbo)": 0.3,
        "0.8s (Fast)": 0.8,
        "1.3s (Balanced)": 1.3,
        "2.2s (Detailed)": 2.2,
    }
    current_speed_label = next(
        (k for k, v in speed_options.items() if abs(v - st.session_state.sim_speed) < 0.05),
        "0.8s (Fast)",
    )
    selected_speed_label = st.selectbox(
        "Autonomous round interval",
        options=list(speed_options.keys()),
        index=list(speed_options.keys()).index(current_speed_label),
    )
    st.session_state.sim_speed = speed_options[selected_speed_label]

    st.divider()
    st.markdown("### ⚙ Passive Daily Drains")
    drains_locked = engine.current_round > 0 or sim_status == "running"
    st.number_input(
        "Budget Drain / Day (₹)",
        min_value=0,
        max_value=15000,
        step=500,
        key="cfg_budget_drain",
        disabled=drains_locked,
    )
    st.number_input(
        "Crowd Hype Drain / Day (%)",
        min_value=0.0,
        max_value=15.0,
        step=0.5,
        key="cfg_hype_drain",
        disabled=drains_locked,
    )
    st.number_input(
        "Team Energy Drain / Day (%)",
        min_value=0.0,
        max_value=20.0,
        step=0.5,
        key="cfg_energy_drain",
        disabled=drains_locked,
    )

    st.checkbox(
        "Use Fixed Random Seed",
        key="cfg_use_seed",
        disabled=drains_locked,
        help="Enable for reproducible crisis sequences across resets.",
    )
    if st.session_state.cfg_use_seed:
        st.number_input(
            "Seed Value",
            min_value=0,
            max_value=999999,
            step=1,
            key="cfg_seed",
            disabled=drains_locked,
        )
    if drains_locked:
        st.caption("Reset simulation to modify drain settings or seed.")

# --- DASHBOARD HEADER ---
if engine.outcome_status == "SUCCESS":
    badge_text = "EVENT EXECUTED"
    badge_bg = "rgba(16, 185, 129, 0.16)"
    badge_border = "#10b981"
    badge_color = "#34d399"
elif engine.outcome_status in ("BANKRUPTCY", "BURNOUT"):
    badge_text = engine.outcome_status
    badge_bg = "rgba(239, 68, 68, 0.18)"
    badge_border = "#ef4444"
    badge_color = "#f87171"
elif sim_status == "running":
    badge_text = "AUTONOMOUS RUNNING"
    badge_bg = "rgba(56, 189, 248, 0.16)"
    badge_border = "#38bdf8"
    badge_color = "#38bdf8"
elif sim_status == "paused":
    badge_text = f"PAUSED • {st.session_state.sim_mode.upper()}"
    badge_bg = "rgba(245, 158, 11, 0.16)"
    badge_border = "#f59e0b"
    badge_color = "#fbbf24"
else:
    badge_text = "STANDBY • READY"
    badge_bg = "rgba(139, 92, 246, 0.16)"
    badge_border = "#8b5cf6"
    badge_color = "#c4b5fd"

st.markdown(
    f"""
<div class="cmd-header">
  <div>
    <div class="cmd-kicker">Autonomous Crisis Management System</div>
    <h1 class="cmd-title">AI EVENT MANAGER</h1>
    <div class="cmd-subtitle">15-Day Event Countdown Simulation &bull; Mode: {html.escape(st.session_state.sim_mode)}</div>
  </div>
  <div>
    <span class="status-pill" style="background:{badge_bg}; border:1px solid {badge_border}; color:{badge_color};">
      ● {html.escape(badge_text)}
    </span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# --- QUICK TOP COMMAND BAR (mirrors sidebar controls cleanly) ---
top_c1, top_c2, top_c3, top_c4, top_c5 = st.columns(5)
with top_c1:
    st.button(
        "▶ Start Autonomous",
        key="top_start",
        use_container_width=True,
        type="primary",
        disabled=(sim_status == "running" or engine.is_game_over),
        on_click=on_start_autonomous,
    )
with top_c2:
    st.button(
        "⏸ Pause",
        key="top_pause",
        use_container_width=True,
        disabled=(sim_status != "running"),
        on_click=on_pause,
    )
with top_c3:
    st.button(
        "⏯ Resume",
        key="top_resume",
        use_container_width=True,
        disabled=(sim_status != "paused" or engine.is_game_over),
        on_click=on_resume,
    )
with top_c4:
    st.button(
        "⏭ Next Round",
        key="top_next",
        use_container_width=True,
        disabled=(sim_status == "running" or engine.is_game_over),
        on_click=on_next_round,
    )
with top_c5:
    st.button(
        "↺ Reset",
        key="top_reset",
        use_container_width=True,
        on_click=on_reset,
    )

# --- GAME OVER / SUCCESS BANNER (SECTION 10) ---
if engine.is_game_over:
    if engine.outcome_status == "SUCCESS":
        b_bg = "rgba(16, 185, 129, 0.14)"
        b_border = "#10b981"
        b_title_color = "#34d399"
        b_icon = "✅"
    else:
        b_bg = "rgba(239, 68, 68, 0.16)"
        b_border = "#ef4444"
        b_title_color = "#f87171"
        b_icon = "🚨"
    st.markdown(
        f"""
<div class="outcome-banner" style="background:{b_bg}; border-color:{b_border};">
  <div style="font-size:1.25rem; font-weight:800; color:{b_title_color}; letter-spacing:0.03em;">
    {b_icon} {html.escape(engine.outcome_message)}
  </div>
  <div style="color:#cbd5e1; font-size:0.92rem; margin-top:0.35rem;">
    Simulation terminated after {engine.current_round} simulated day(s). Review the Final Performance Evaluation below or click Reset to run another scenario.
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

# --- SECTION A: LIVE RESOURCE MONITORING ---
st.markdown('<div class="section-heading">📊 Live Resource Monitoring</div>', unsafe_allow_html=True)

latest_log: Optional[RoundLog] = engine.logs[-1] if engine.logs else None


def _delta_badge(delta: Optional[float], unit: str = "", is_currency: bool = False) -> str:
    if delta is None:
        return '<span class="kpi-delta" style="background:rgba(148,163,184,0.12); color:#94a3b8;">Baseline</span>'
    if delta > 0:
        bg, fg = "rgba(16,185,129,0.16)", "#34d399"
        txt = f"+{format_inr(delta)}" if is_currency else f"+{delta:.1f}{unit}"
    elif delta < 0:
        bg, fg = "rgba(239,68,68,0.16)", "#f87171"
        txt = format_inr(delta) if is_currency else f"{delta:.1f}{unit}"
    else:
        bg, fg = "rgba(148,163,184,0.14)", "#cbd5e1"
        txt = "₹0" if is_currency else f"0.0{unit}"
    return f'<span class="kpi-delta" style="background:{bg}; color:{fg};">{txt}</span>'


def _bar_color(value: float, warn: float, crit: float) -> str:
    if value <= crit:
        return "#ef4444"
    if value <= warn:
        return "#f59e0b"
    return "#10b981"


m1, m2, m3, m4 = st.columns(4)

with m1:
    budget_pct = max(0.0, min(100.0, (engine.budget / float(engine.config.initial_budget)) * 100.0))
    budget_color = _bar_color(
        engine.budget,
        engine.config.warning_budget_threshold,
        engine.config.critical_budget_threshold,
    )
    b_delta_html = _delta_badge(latest_log.delta_budget if latest_log else None, is_currency=True)
    st.markdown(
        f"""
<div class="kpi-card">
  <div class="kpi-label">Budget – ₹</div>
  <div class="kpi-value-row">
    <span class="kpi-value">{format_inr(engine.budget)}</span>
    {b_delta_html}
  </div>
  <div class="progress-track">
    <div class="progress-fill" style="width:{budget_pct:.1f}%; background:{budget_color};"></div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m2:
    hype_color = _bar_color(
        engine.crowd_hype,
        engine.config.warning_hype_threshold,
        engine.config.critical_hype_threshold,
    )
    h_delta_html = _delta_badge(latest_log.delta_hype if latest_log else None, unit="%")
    st.markdown(
        f"""
<div class="kpi-card">
  <div class="kpi-label">Crowd Hype – %</div>
  <div class="kpi-value-row">
    <span class="kpi-value">{engine.crowd_hype:.1f}%</span>
    {h_delta_html}
  </div>
  <div class="progress-track">
    <div class="progress-fill" style="width:{engine.crowd_hype:.1f}%; background:{hype_color};"></div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m3:
    energy_color = _bar_color(
        engine.team_energy,
        engine.config.warning_energy_threshold,
        engine.config.critical_energy_threshold,
    )
    e_delta_html = _delta_badge(latest_log.delta_energy if latest_log else None, unit="%")
    st.markdown(
        f"""
<div class="kpi-card">
  <div class="kpi-label">Team Energy – %</div>
  <div class="kpi-value-row">
    <span class="kpi-value">{engine.team_energy:.1f}%</span>
    {e_delta_html}
  </div>
  <div class="progress-track">
    <div class="progress-fill" style="width:{engine.team_energy:.1f}%; background:{energy_color};"></div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

with m4:
    days_elapsed_pct = ((engine.config.total_days - engine.days_remaining) / float(engine.config.total_days)) * 100.0
    d_badge = (
        '<span class="kpi-delta" style="background:rgba(56,189,248,0.16); color:#38bdf8;">-1 Day</span>'
        if latest_log
        else '<span class="kpi-delta" style="background:rgba(139,92,246,0.16); color:#c4b5fd;">T-Minus</span>'
    )
    st.markdown(
        f"""
<div class="kpi-card">
  <div class="kpi-label">Days Remaining</div>
  <div class="kpi-value-row">
    <span class="kpi-value">{engine.days_remaining} <span style="font-size:0.95rem;color:#94a3b8;">/ {engine.config.total_days}</span></span>
    {d_badge}
  </div>
  <div class="progress-track">
    <div class="progress-fill" style="width:{days_elapsed_pct:.1f}%; background:linear-gradient(90deg,#38bdf8,#8b5cf6);"></div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# --- SECTION B & C: AI AGENT CONTROL CENTRE & CRISIS ALERTS ---
col_left, col_right = st.columns([1.05, 1.35], gap="large")

with col_left:
    st.markdown('<div class="section-heading">🚨 Crisis Alert Monitor</div>', unsafe_allow_html=True)
    if latest_log is None:
        st.markdown(
            """
<div class="panel-card">
  <div style="color:#94a3b8; font-size:0.95rem; line-height:1.55;">
    <strong style="color:#f8fafc;">No active crisis yet.</strong><br/>
    Press <strong>Start Autonomous</strong> to watch the AI manage all 15 days automatically, or click <strong>Next Round</strong> to step through one crisis at a time.
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        crisis = latest_log.crisis
        sev_color = SEVERITY_COLORS.get(crisis.severity, "#38bdf8")
        st.markdown(
            f"""
<div class="panel-card" style="border-color:{sev_color};">
  <div class="crisis-banner" style="background:linear-gradient(135deg, rgba(15,23,42,0.9), rgba(30,41,59,0.55)); border-left:4px solid {sev_color};">
    <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem; margin-bottom:0.45rem;">
      <span style="font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#94a3b8;">
        {html.escape(latest_log.day_label)} &bull; {html.escape(crisis.category.upper())}
      </span>
      <span style="background:{sev_color}26; color:{sev_color}; border:1px solid {sev_color}; padding:0.18rem 0.65rem; border-radius:999px; font-size:0.72rem; font-weight:800; letter-spacing:0.08em;">
        {html.escape(crisis.severity)} SEVERITY
      </span>
    </div>
    <div style="font-size:1.22rem; font-weight:800; color:#f8fafc; margin-bottom:0.4rem;">
      {html.escape(crisis.name)}
    </div>
    <div style="font-size:0.9rem; color:#cbd5e1; line-height:1.5;">
      {html.escape(crisis.description)}
    </div>
  </div>
  <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:0.65rem;">
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Budget Shock</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#f87171;">{format_inr(crisis.budget_impact)}</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Hype Shock</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#fbbf24;">{crisis.hype_impact:+.1f}%</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Energy Shock</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#fb7185;">{crisis.energy_impact:+.1f}%</div>
    </div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

    # Show passive drain telemetry summary
    st.markdown(
        f"""
<div class="panel-card" style="padding:0.95rem 1.15rem;">
  <div class="telemetry-label">Active Passive Daily Drain Schedule</div>
  <div style="font-size:0.86rem; color:#cbd5e1; font-family:'JetBrains Mono',monospace;">
    Budget: -{format_inr(engine.config.passive_budget_drain)}/day &nbsp;|&nbsp;
    Hype: -{engine.config.passive_hype_drain:.1f}%/day &nbsp;|&nbsp;
    Energy: -{engine.config.passive_energy_drain:.1f}%/day
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

with col_right:
    st.markdown('<div class="section-heading">🤖 AI Agent Control Centre</div>', unsafe_allow_html=True)
    if latest_log is None:
        st.markdown(
            """
<div class="panel-card">
  <div class="telemetry-box">
    <div class="telemetry-label">Current AI Status</div>
    <div class="telemetry-text">Autonomous Multi-Criteria Decision Engine initialized and standing by at Day 15.</div>
  </div>
  <div class="telemetry-box" style="margin-bottom:0;">
    <div class="telemetry-label">Decision Architecture</div>
    <div class="telemetry-text">Evaluates financial stability, crowd engagement, team sustainability, crisis synergy, remaining timeline, risk exposure, and multi-resource balance every round without human intervention.</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        rep = latest_log.decision_report
        act = rep.selected_action
        ai_status_label = (
            "MISSION COMPLETE"
            if engine.outcome_status == "SUCCESS"
            else f"HALTED ({engine.outcome_status})"
            if engine.is_game_over
            else "AUTONOMOUSLY EXECUTING"
            if sim_status == "running"
            else "AWAITING NEXT ROUND"
        )
        outcome_badge_color = "#34d399" if latest_log.action_succeeded else "#fbbf24"
        outcome_badge_text = "FULL SUCCESS" if latest_log.action_succeeded else "PARTIAL MITIGATION"

        st.markdown(
            f"""
<div class="panel-card">
  <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.75rem;">
    <span style="font-size:0.82rem; font-weight:700; color:#38bdf8; font-family:'JetBrains Mono',monospace;">
      AI STATUS: {html.escape(ai_status_label)} &bull; {html.escape(latest_log.day_label)}
    </span>
    <span style="font-size:0.75rem; font-weight:700; color:{outcome_badge_color}; border:1px solid {outcome_badge_color}; padding:0.15rem 0.55rem; border-radius:999px;">
      {outcome_badge_text}
    </span>
  </div>

  <div class="action-highlight">
    <div style="font-size:0.72rem; font-weight:700; text-transform:uppercase; letter-spacing:0.12em; color:#c4b5fd;">
      Selected Strategic Action ({html.escape(act.category.upper())} &bull; Cost {format_inr(act.cost)})
    </div>
    <div style="font-size:1.18rem; font-weight:800; color:#f8fafc; margin-top:0.2rem;">
      ⚡ {html.escape(act.name)}
    </div>
    <div style="font-size:0.86rem; color:#cbd5e1; margin-top:0.25rem;">
      {html.escape(act.description)}
    </div>
  </div>

  <div class="telemetry-box">
    <div class="telemetry-label">AI Analysis &bull; Current Situation</div>
    <div class="telemetry-text">{html.escape(rep.current_situation)}</div>
  </div>
  <div class="telemetry-box">
    <div class="telemetry-label">Main Identified Threat &amp; Resource Priority</div>
    <div class="telemetry-text">
      {html.escape(rep.main_identified_threat)}<br/>
      <span style="color:#38bdf8; font-family:'JetBrains Mono',monospace; font-size:0.82rem;">Priority: {html.escape(rep.resource_priority)}</span>
    </div>
  </div>
  <div class="telemetry-box">
    <div class="telemetry-label">Decision Explanation</div>
    <div class="telemetry-text">{html.escape(rep.reason_for_selection)}</div>
  </div>
  <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.65rem;">
    <div class="telemetry-box" style="margin-bottom:0;">
      <div class="telemetry-label">Expected Outcome</div>
      <div class="telemetry-text" style="font-size:0.83rem;">{html.escape(rep.expected_outcome)}</div>
    </div>
    <div class="telemetry-box" style="margin-bottom:0;">
      <div class="telemetry-label">Actual Action Result</div>
      <div class="telemetry-text" style="font-size:0.83rem;">{html.escape(rep.actual_outcome)}</div>
    </div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

        with st.expander("View AI Candidate Action Scoring Matrix (Top Evaluated Options)"):
            cand_rows = [
                {
                    "Action": c.action.name,
                    "Cost (₹)": format_inr(c.action.cost),
                    "Total Score": c.total_score,
                    "Financial": c.financial_score,
                    "Hype": c.hype_score,
                    "Energy": c.energy_score,
                    "Crisis Synergy": c.crisis_mitigation_score,
                    "Balance": c.balance_score,
                }
                for c in rep.evaluated_candidates[:6]
            ]
            st.dataframe(pd.DataFrame(cand_rows), use_container_width=True, hide_index=True)

# --- SECTION 11: FINAL PERFORMANCE EVALUATION (shown when finished) ---
if engine.is_game_over:
    report = evaluate_simulation(engine)
    st.markdown('<div class="section-heading">🏆 Final Performance Evaluation</div>', unsafe_allow_html=True)

    score_color = (
        "#10b981"
        if report.overall_score >= 75
        else "#38bdf8"
        if report.overall_score >= 60
        else "#f59e0b"
        if report.overall_score >= 40
        else "#ef4444"
    )

    f_col1, f_col2 = st.columns([1.0, 1.8], gap="large")
    with f_col1:
        st.markdown(
            f"""
<div class="panel-card" style="text-align:center; border-color:{score_color};">
  <div class="telemetry-label">Overall Performance Score</div>
  <div style="font-size:3.2rem; font-weight:800; font-family:'JetBrains Mono',monospace; color:{score_color}; line-height:1.1;">
    {report.overall_score:.1f}<span style="font-size:1.3rem; color:#94a3b8;"> / 100</span>
  </div>
  <div style="margin-top:0.6rem;">
    <span style="background:{score_color}26; color:{score_color}; border:1px solid {score_color}; padding:0.3rem 0.9rem; border-radius:999px; font-weight:800; font-size:0.85rem; letter-spacing:0.08em;">
      {html.escape(report.classification)}
    </span>
  </div>
  <div style="margin-top:1rem; font-size:0.86rem; color:#cbd5e1;">
    Outcome: <strong>{html.escape(report.outcome_status)}</strong>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

    with f_col2:
        rec_items = "".join(f"<li style='margin-bottom:0.35rem;'>{html.escape(r)}</li>" for r in report.recommendations)
        st.markdown(
            f"""
<div class="panel-card">
  <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:0.65rem; margin-bottom:0.85rem;">
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Final Budget</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#f8fafc;">{format_inr(report.final_budget)}</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Final Crowd Hype</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#f8fafc;">{report.final_crowd_hype:.1f}%</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Final Team Energy</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#f8fafc;">{report.final_team_energy:.1f}%</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Crises Encountered</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#38bdf8;">{report.crises_encountered}</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Crises Managed</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#34d399;">{report.crises_successfully_managed}</div>
    </div>
    <div class="telemetry-box" style="margin:0;">
      <div class="telemetry-label">Actions Executed</div>
      <div style="font-family:'JetBrains Mono',monospace; font-weight:700; color:#c4b5fd;">{report.total_actions_executed}</div>
    </div>
  </div>
  <div class="telemetry-box" style="margin-bottom:0;">
    <div class="telemetry-label">Strategic Recommendations</div>
    <ul style="margin:0.3rem 0 0 1.1rem; padding:0; color:#e2e8f0; font-size:0.88rem; line-height:1.45;">
      {rec_items}
    </ul>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )

# --- SECTION D: RESOURCE ANALYTICS (PLOTLY) ---
st.markdown('<div class="section-heading">📈 Resource Analytics</div>', unsafe_allow_html=True)

hist_df = engine.get_history_dataframe()


def _style_fig(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#f1f5f9")),
        paper_bgcolor="rgba(13, 21, 38, 0.92)",
        plot_bgcolor="rgba(10, 16, 30, 0.75)",
        font=dict(color="#cbd5e1", family="Inter, sans-serif"),
        margin=dict(l=48, r=20, t=44, b=36),
        height=290,
        xaxis=dict(title="Timeline", gridcolor="rgba(148,163,184,0.1)", zeroline=False),
        yaxis=dict(title=y_title, gridcolor="rgba(148,163,184,0.1)", zeroline=False),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


c1, c2 = st.columns(2)
with c1:
    fig_budget = go.Figure()
    fig_budget.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=hist_df["budget"],
            mode="lines+markers",
            name="Budget (₹)",
            line=dict(color="#38bdf8", width=3),
            marker=dict(size=7, color="#38bdf8"),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.12)",
            customdata=hist_df[["crisis", "action"]],
            hovertemplate="<b>%{x}</b><br>Budget: ₹%{y:,.0f}<br>Crisis: %{customdata[0]}<br>Action: %{customdata[1]}<extra></extra>",
        )
    )
    fig_budget.update_yaxes(rangemode="tozero")
    st.plotly_chart(_style_fig(fig_budget, "1. Budget Trend (₹)", "Rupees (₹)"), use_container_width=True)

with c2:
    fig_hype = go.Figure()
    fig_hype.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=hist_df["crowd_hype"],
            mode="lines+markers",
            name="Crowd Hype (%)",
            line=dict(color="#a78bfa", width=3),
            marker=dict(size=7, color="#a78bfa"),
            fill="tozeroy",
            fillcolor="rgba(167, 139, 250, 0.13)",
            customdata=hist_df[["crisis", "action"]],
            hovertemplate="<b>%{x}</b><br>Hype: %{y:.1f}%<br>Crisis: %{customdata[0]}<br>Action: %{customdata[1]}<extra></extra>",
        )
    )
    fig_hype.update_yaxes(range=[0, 105])
    st.plotly_chart(_style_fig(fig_hype, "2. Crowd Hype Trend (%)", "Percentage (%)"), use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    fig_energy = go.Figure()
    fig_energy.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=hist_df["team_energy"],
            mode="lines+markers",
            name="Team Energy (%)",
            line=dict(color="#10b981", width=3),
            marker=dict(size=7, color="#10b981"),
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.12)",
            customdata=hist_df[["crisis", "action"]],
            hovertemplate="<b>%{x}</b><br>Energy: %{y:.1f}%<br>Crisis: %{customdata[0]}<br>Action: %{customdata[1]}<extra></extra>",
        )
    )
    fig_energy.update_yaxes(range=[0, 105])
    st.plotly_chart(_style_fig(fig_energy, "3. Team Energy Trend (%)", "Percentage (%)"), use_container_width=True)

with c4:
    budget_index = (hist_df["budget"] / float(engine.config.initial_budget)) * 100.0
    fig_combined = go.Figure()
    fig_combined.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=budget_index,
            mode="lines+markers",
            name="Budget (% of Initial)",
            line=dict(color="#38bdf8", width=2.5),
        )
    )
    fig_combined.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=hist_df["crowd_hype"],
            mode="lines+markers",
            name="Crowd Hype (%)",
            line=dict(color="#a78bfa", width=2.5),
        )
    )
    fig_combined.add_trace(
        go.Scatter(
            x=hist_df["label"],
            y=hist_df["team_energy"],
            mode="lines+markers",
            name="Team Energy (%)",
            line=dict(color="#10b981", width=2.5),
        )
    )
    fig_combined.update_yaxes(rangemode="tozero")
    st.plotly_chart(
        _style_fig(fig_combined, "4. Combined Resource Performance (%)", "Normalized Index (%)"),
        use_container_width=True,
    )

# --- SECTION E: ACTIVITY LOG & ROUND INSPECTOR ---
st.markdown('<div class="section-heading">📜 Chronological Activity Log</div>', unsafe_allow_html=True)

log_df = engine.get_activity_log_dataframe()
if log_df.empty:
    st.info("Activity log will populate automatically once Day 1 begins.")
else:
    st.dataframe(log_df, use_container_width=True, hide_index=True)

    # Round Inspector for previous rounds
    st.markdown("#### 🔍 Inspect Previous Round")
    day_options = [f"Day {entry.round_number} – {entry.crisis.name}" for entry in engine.logs]
    selected_idx = st.selectbox(
        "Select a completed round to inspect full AI decision telemetry",
        options=list(range(len(day_options))),
        format_func=lambda idx: day_options[idx],
        index=len(day_options) - 1,
    )
    inspected: RoundLog = engine.logs[selected_idx]
    st.markdown(
        f"""
<div class="panel-card">
  <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.6rem;">
    <strong style="color:#38bdf8;">{html.escape(inspected.day_label)} &bull; {html.escape(inspected.crisis.name)} ({html.escape(inspected.crisis.severity)})</strong>
    <span style="font-family:'JetBrains Mono',monospace; font-size:0.84rem; color:#cbd5e1;">
      End State: {format_inr(inspected.end_budget)} | Hype {inspected.end_hype:.1f}% | Energy {inspected.end_energy:.1f}%
    </span>
  </div>
  <div class="telemetry-box">
    <div class="telemetry-label">Situation &amp; Threat</div>
    <div class="telemetry-text">{html.escape(inspected.decision_report.current_situation)}<br/>{html.escape(inspected.decision_report.main_identified_threat)}</div>
  </div>
  <div class="telemetry-box">
    <div class="telemetry-label">AI Action &amp; Reasoning</div>
    <div class="telemetry-text"><strong>{html.escape(inspected.decision_report.selected_action.name)}</strong>: {html.escape(inspected.decision_report.reason_for_selection)}</div>
  </div>
  <div class="telemetry-box" style="margin-bottom:0;">
    <div class="telemetry-label">Expected vs Actual Outcome</div>
    <div class="telemetry-text">{html.escape(inspected.decision_report.expected_outcome)}<br/>{html.escape(inspected.decision_report.actual_outcome)}</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

# --- AUTONOMOUS SIMULATION LOOP DRIVER ---
if st.session_state.sim_status == "running" and not engine.is_game_over:
    time.sleep(float(st.session_state.sim_speed))
    engine.step_round()
    if engine.is_game_over:
        st.session_state.sim_status = "finished"
    st.rerun()
