"""Final performance evaluation and analytics report generator."""

from dataclasses import dataclass
from typing import List

from config import PERFORMANCE_TIERS, format_inr
from engine import SimulationEngine


@dataclass
class PerformanceReport:
    """Comprehensive post-simulation evaluation and recommendations."""

    overall_score: float
    classification: str
    outcome_status: str
    outcome_message: str
    final_budget: float
    final_crowd_hype: float
    final_team_energy: float
    days_completed: int
    crises_encountered: int
    crises_successfully_managed: int
    total_actions_executed: int
    financial_stability_score: float
    crisis_handling_score: float
    recommendations: List[str]


def evaluate_simulation(engine: SimulationEngine) -> PerformanceReport:
    """Compute final performance score (0-100), category, and strategic recommendations."""
    logs = engine.logs
    total_rounds = len(logs)
    successful_actions = sum(1 for log in logs if log.action_succeeded)

    # A crisis is considered managed if the action succeeded or kept resources above critical
    crises_managed = sum(
        1
        for log in logs
        if log.action_succeeded
        or (
            log.end_budget > engine.config.critical_budget_threshold
            and log.end_energy > engine.config.critical_energy_threshold
        )
    )

    # Component scores (total = 100)
    # 1. Final Budget (25 pts): 100k+ gives full 25 pts
    budget_score = min(
        25.0, max(0.0, (engine.budget / float(engine.config.healthy_budget_reference)) * 25.0)
    )

    # 2. Final Crowd Hype (25 pts)
    hype_score = min(25.0, max(0.0, (engine.crowd_hype / 100.0) * 25.0))

    # 3. Final Team Energy (20 pts)
    energy_score = min(20.0, max(0.0, (engine.team_energy / 100.0) * 20.0))

    # 4. Financial Stability throughout simulation (15 pts)
    if total_rounds > 0:
        min_budget_seen = min(log.end_budget for log in logs)
        healthy_rounds = sum(
            1 for log in logs if log.end_budget >= engine.config.critical_budget_threshold
        )
        stability_ratio = (
            0.5 * min(1.0, min_budget_seen / float(engine.config.warning_budget_threshold))
            + 0.5 * (healthy_rounds / float(total_rounds))
        )
        financial_stability_score = round(15.0 * max(0.0, min(1.0, stability_ratio)), 1)
    else:
        financial_stability_score = 0.0

    # 5. Crisis handling & action success (15 pts)
    if total_rounds > 0:
        crisis_ratio = (0.6 * (crises_managed / total_rounds)) + (
            0.4 * (successful_actions / total_rounds)
        )
        crisis_handling_score = round(15.0 * crisis_ratio, 1)
    else:
        crisis_handling_score = 0.0

    raw_score = (
        budget_score
        + hype_score
        + energy_score
        + financial_stability_score
        + crisis_handling_score
    )

    # Survival factor if terminated early due to bankruptcy or burnout
    if engine.outcome_status in ("BANKRUPTCY", "BURNOUT"):
        survival_fraction = total_rounds / float(engine.config.total_days)
        overall_score = round(min(39.0, raw_score * 0.45 * survival_fraction + 10.0 * survival_fraction), 1)
        classification = f"FAILED – {engine.outcome_status}"
    else:
        overall_score = round(min(100.0, max(0.0, raw_score)), 1)
        classification = "POOR"
        for threshold, label in PERFORMANCE_TIERS:
            if overall_score >= threshold:
                classification = label
                break

    recommendations = _build_recommendations(engine, successful_actions, total_rounds)

    return PerformanceReport(
        overall_score=overall_score,
        classification=classification,
        outcome_status=engine.outcome_status,
        outcome_message=engine.outcome_message,
        final_budget=engine.budget,
        final_crowd_hype=engine.crowd_hype,
        final_team_energy=engine.team_energy,
        days_completed=total_rounds,
        crises_encountered=total_rounds,
        crises_successfully_managed=crises_managed,
        total_actions_executed=total_rounds,
        financial_stability_score=financial_stability_score,
        crisis_handling_score=crisis_handling_score,
        recommendations=recommendations,
    )


def _build_recommendations(
    engine: SimulationEngine,
    successful_actions: int,
    total_rounds: int,
) -> List[str]:
    """Generate tailored improvement recommendations based on run telemetry."""
    recs: List[str] = []

    if engine.outcome_status == "BANKRUPTCY":
        recs.append(
            "Build an earlier liquidity buffer via sponsorship diversification and vendor "
            "renegotiations before consecutive high-cost crises deplete cash reserves."
        )
    elif engine.budget < engine.config.warning_budget_threshold:
        recs.append(
            f"Final budget ({format_inr(engine.budget)}) finished in the tight zone; "
            "prioritize revenue-generating ticket offers or cost controls mid-campaign."
        )

    if engine.outcome_status == "BURNOUT":
        recs.append(
            "Schedule proactive volunteer onboarding and team recovery days whenever team "
            "energy dips below 40% to absorb sudden staff or weather shocks."
        )
    elif engine.team_energy < 50.0:
        recs.append(
            f"Team energy ended at {engine.team_energy:.1f}%; delegate operational load "
            "earlier using temporary volunteers to sustain execution quality."
        )

    if engine.crowd_hype < 60.0:
        recs.append(
            f"Final crowd hype ({engine.crowd_hype:.1f}%) has upside potential; allocate "
            "surplus late-stage budget toward promotional and social engagement sprints."
        )

    if total_rounds > 0 and (successful_actions / total_rounds) < 0.80:
        recs.append(
            "Action execution reliability fell below 80%; keep contingency vendors and "
            "pre-vetted backups on standby to reduce mitigation variance."
        )

    if not recs:
        recs.append(
            "Outstanding autonomous balance across finances, audience engagement, and team "
            "well-being. Maintain diversified contingency reserves for even higher resilience."
        )

    return recs
