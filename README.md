# AI Event Manager – Autonomous Crisis Management System

An autonomous 15-day turn-based crisis simulation where an intelligent multi-criteria AI agent acts as the event manager of a flagship college fest / startup launch, balancing **Budget (₹)**, **Crowd Hype (%)**, **Team Energy (%)**, and **Deadlines (15 Days Remaining)** without external APIs or human intervention.

---

## Project Architecture

```text
AI_Event_Manager/
│
├── app.py               # Streamlit dark-mode command-centre dashboard
├── engine.py            # 10-step turn-based simulation engine & state history
├── ai_agent.py          # Weighted multi-criteria autonomous decision-making agent
├── crisis_generator.py  # 12 distinct randomized crisis scenarios across 4 severities
├── actions.py           # 12 strategic actions with synergies, costs & probabilities
├── config.py            # Simulation defaults, thresholds & INR formatting utilities
├── evaluator.py         # Post-simulation scoring (0–100), classification & advice
├── requirements.txt     # Python dependencies
├── README.md            # Setup, execution & usage guide
└── tests/
    └── test_simulation.py  # Comprehensive automated QA suite
```

---

## Installation & Setup

### Prerequisites
- Python **3.11 or later** (verified on Python 3.14)

### Install Dependencies

From inside the `AI_Event_Manager` directory, run:

```bash
python -m pip install -r requirements.txt
```

*(Using `python -m pip` works reliably even on Windows systems where `pip.exe` is restricted.)*

---

## Launching the Application

From the `AI_Event_Manager` folder:

```bash
python -m streamlit run app.py
```

Or from the parent workspace folder:

```bash
python -m streamlit run AI_Event_Manager/app.py
```

Streamlit will open the dashboard automatically in your browser (typically at `http://localhost:8501`).

---

## Using the Dashboard

1. **Full Autonomous Mode:** Click **▶ Start** (or **▶ Start Autonomous**) to watch the AI manage all 15 days independently at your chosen simulation speed (`0.3s` to `2.2s` per round).
2. **Step-by-Step Mode:** Click **⏭ Next Round** to advance one simulated day at a time. The AI still selects and executes the optimal strategic action independently every round.
3. **Pause / Resume / Reset:** Pause mid-simulation, inspect any prior round in the **Chronological Activity Log**, resume execution, or reset back to Day 15.
4. **Custom Settings (Before Starting):** Adjust daily passive resource drains or enable a fixed random seed in the left sidebar prior to Day 1.

---

## Running Automated Tests

```bash
python -m pytest tests/test_simulation.py -v
```
