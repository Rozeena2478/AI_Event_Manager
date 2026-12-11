"""Autonomous Multi-Criteria Decision-Making (MCDM) AI Event Manager Agent."""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from actions import StrategicAction, get_affordable_actions
from config import SEVERITY_WEIGHTS, SimulationConfig, format_inr
from crisis_generator import Crisis


@dataclass
class ActionEvaluation:
    """Detailed multi-criteria scoring breakdown for a candidate action."""

    action: StrategicAction
    total_score: float
    financial_score: float
    hype_score: float
    energy_score: float
    crisis_mitigation_score: float
    time_alignment_score: float
    risk_score: float
    balance_score: float
    guardrail_penalty: float


@dataclass
class AIDecisionReport:
    """Structured explanation and decision telemetry for a single simulation round."""

    current_situation: str
    main_identified_threat: str
    resource_priority: str
    selected_action: StrategicAction
    reason_for_selection: str
    expected_outcome: str
    actual_outcome: str
    most_critical_resource: str
    priority_weights: Dict[str, float]
    evaluated_candidates: List[ActionEvaluation]


class AutonomousEventAgent:
    """Weighted multi-criteria AI agent that selects one strategic action per round."""

    def __init__(self, config: SimulationConfig) -> None:
        self.config = config

    def analyze_and_decide(
        self,
        budget: float,
        crowd_hype: float,
        team_energy: float,
        days_remaining: int,
        crisis: Crisis,
        previous_state: Optional[Dict[str, float]] = None,
    ) -> AIDecisionReport:
        """Analyze current simulation state and crisis, score affordable actions, and pick best."""
        urgencies, declining_resources = self._compute_resource_urgencies(
            budget=budget,
            crowd_hype=crowd_hype,
            team_energy=team_energy,
            days_remaining=days_remaining,
            previous_state=previous_state,
        )

        affordable_actions = get_affordable_actions(budget)
        if not affordable_actions:
            # Safety fallback: find lowest-cost action(s) if budget somehow blocks all
            raise RuntimeError("No affordable actions available for current state.")

        evaluations: List[ActionEvaluation] = [
            self._score_action(
                action=action,
                budget=budget,
                crowd_hype=crowd_hype,
                team_energy=team_energy,
                days_remaining=days_remaining,
                crisis=crisis,
                urgencies=urgencies,
                declining_count=len(declining_resources),
            )
            for action in affordable_actions
        ]
        evaluations.sort(key=lambda item: item.total_score, reverse=True)
        best = evaluations[0]

        most_critical = max(urgencies, key=lambda k: urgencies[k])
        ordered_priorities = sorted(urgencies.items(), key=lambda item: item[1], reverse=True)
        priority_str = " > ".join(
            f"{name} ({weight:.2f})" for name, weight in ordered_priorities
        )

        situation = self._build_situation_summary(
            budget, crowd_hype, team_energy, days_remaining, declining_resources
        )
        threat = (
            f"[{crisis.severity}] {crisis.name} — primary pressure on {most_critical} "
            f"(Budget {crisis.budget_impact:+,} INR, Hype {crisis.hype_impact:+.0f}%, "
            f"Energy {crisis.energy_impact:+.0f}%)."
        )
        reason = self._build_selection_reason(
            best=best,
            runner_up=evaluations[1] if len(evaluations) > 1 else None,
            most_critical=most_critical,
            crisis=crisis,
            declining_count=len(declining_resources),
        )
        expected = (
            f"Expected net shift: Budget {format_inr(best.action.expected_net_budget)}, "
            f"Crowd Hype {best.action.expected_hype:+.1f}%, "
            f"Team Energy {best.action.expected_energy:+.1f}% "
            f"(Success probability: {int(round(best.action.success_probability * 100))}%)."
        )

        return AIDecisionReport(
            current_situation=situation,
            main_identified_threat=threat,
            resource_priority=priority_str,
            selected_action=best.action,
            reason_for_selection=reason,
            expected_outcome=expected,
            actual_outcome="Pending execution",
            most_critical_resource=most_critical,
            priority_weights=urgencies,
            evaluated_candidates=evaluations,
        )

    def _compute_resource_urgencies(
        self,
        budget: float,
        crowd_hype: float,
        team_energy: float,
        days_remaining: int,
        previous_state: Optional[Dict[str, float]],
    ) -> Tuple[Dict[str, float], List[str]]:
        """Compute dynamic non-linear urgency weights for Budget, Crowd Hype, and Team Energy."""
        budget_ratio = max(0.0, min(1.5, budget / float(self.config.healthy_budget_reference)))
        hype_ratio = max(0.0, min(1.0, crowd_hype / self.config.max_hype))
        energy_ratio = max(0.0, min(1.0, team_energy / self.config.max_energy))
        time_elapsed_ratio = 1.0 - (days_remaining / float(self.config.total_days))

        # Non-linear urgency curves that spike near failure thresholds
        budget_deficit = max(0.0, 1.0 - budget_ratio)
        budget_urgency = 0.25 + 1.85 * (budget_deficit ** 1.55)
        if budget <= self.config.critical_budget_threshold:
            budget_urgency += 1.25
        elif budget <= self.config.warning_budget_threshold:
            budget_urgency += 0.35

        hype_urgency = 0.25 + 1.65 * ((1.0 - hype_ratio) ** 1.45)
        if crowd_hype <= self.config.critical_hype_threshold:
            hype_urgency += 0.70
        elif crowd_hype <= self.config.warning_hype_threshold:
            hype_urgency += 0.25
        # Late-game push for crowd hype if survival resources aren't critical
        if (
            budget > self.config.critical_budget_threshold
            and team_energy > self.config.critical_energy_threshold
        ):
            hype_urgency += 0.45 * time_elapsed_ratio

        energy_urgency = 0.20 + 2.00 * ((1.0 - energy_ratio) ** 1.65)
        if team_energy <= self.config.critical_energy_threshold:
            energy_urgency += 1.30
        elif team_energy <= self.config.warning_energy_threshold:
            energy_urgency += 0.35

        # Boost urgency slightly for resources actively declining since last snapshot
        declining: List[str] = []
        if previous_state:
            if budget < previous_state.get("budget", budget) - 2500:
                declining.append("Budget")
                budget_urgency += 0.15
            if crowd_hype < previous_state.get("crowd_hype", crowd_hype) - 2.0:
                declining.append("Crowd Hype")
                hype_urgency += 0.15
            if team_energy < previous_state.get("team_energy", team_energy) - 3.0:
                declining.append("Team Energy")
                energy_urgency += 0.15

        return (
            {
                "Budget": round(budget_urgency, 3),
                "Crowd Hype": round(hype_urgency, 3),
                "Team Energy": round(energy_urgency, 3),
            },
            declining,
        )

    def _score_action(
        self,
        action: StrategicAction,
        budget: float,
        crowd_hype: float,
        team_energy: float,
        days_remaining: int,
        crisis: Crisis,
        urgencies: Dict[str, float],
        declining_count: int,
    ) -> ActionEvaluation:
        """Compute weighted multi-criteria score for one candidate action."""
        norm_budget_delta = action.expected_net_budget / 15_000.0
        norm_hype_delta = action.expected_hype / 12.0
        norm_energy_delta = action.expected_energy / 15.0

        # 1-3. Resource-weighted expected benefit scores
        financial_score = urgencies["Budget"] * norm_budget_delta
        hype_score = urgencies["Crowd Hype"] * norm_hype_delta
        energy_score = urgencies["Team Energy"] * norm_energy_delta

        # Survival rescue bonuses when a resource is near bankruptcy/burnout
        if budget <= self.config.critical_budget_threshold and action.expected_net_budget > 6_000:
            financial_score += 0.75
        if team_energy <= self.config.critical_energy_threshold and action.expected_energy >= 10.0:
            energy_score += 0.85

        # Diminishing returns when already near ceiling (100%)
        if crowd_hype > 88.0 and action.expected_hype > 0:
            hype_score *= 0.45
        if team_energy > 88.0 and action.expected_energy > 0:
            energy_score *= 0.40

        # 4. Crisis mitigation synergy score
        severity_mult = SEVERITY_WEIGHTS.get(crisis.severity, 1.0)
        synergy = action.crisis_synergies.get(crisis.id, 1.0)
        crisis_mitigation_score = (synergy - 1.0) * 1.10 * severity_mult

        # 5. Remaining time strategic alignment
        time_progress = 1.0 - (days_remaining / float(self.config.total_days))
        time_alignment_score = 0.0
        if time_progress < 0.45 and action.category in ("financial", "team", "operations"):
            time_alignment_score = 0.18
        elif time_progress >= 0.65 and action.category in ("marketing", "balanced"):
            time_alignment_score = 0.22 if budget > self.config.critical_budget_threshold else 0.05

        # 6. Risk exposure & reliability adjustment
        fragility = 0.0
        if budget <= self.config.warning_budget_threshold:
            fragility += 0.5
        if team_energy <= self.config.warning_energy_threshold:
            fragility += 0.5
        risk_score = (action.success_probability - 0.80) * (1.2 + fragility)
        # Penalize high upfront cash outlay when liquidity is tight
        if budget > 0:
            spend_ratio = action.cost / max(1.0, budget)
            if spend_ratio > 0.35:
                risk_score -= (spend_ratio - 0.35) * 1.8

        # 7. Multi-resource balance bonus (critical when 2+ resources are stressed/declining)
        positive_dimensions = sum(
            [
                action.expected_net_budget > 2_000,
                action.expected_hype > 3.0,
                action.expected_energy > 4.0,
            ]
        )
        stressed_dimensions = sum(
            [
                budget < self.config.warning_budget_threshold + 12_000,
                crowd_hype < self.config.warning_hype_threshold + 10.0,
                team_energy < self.config.warning_energy_threshold + 12.0,
            ]
        )
        balance_score = 0.0
        if positive_dimensions >= 3 and (declining_count >= 2 or stressed_dimensions >= 2):
            balance_score = 0.95 + (0.25 if declining_count == 3 else 0.0)
        elif positive_dimensions == 2 and (declining_count >= 2 or stressed_dimensions >= 2):
            balance_score = 0.25

        # 8. Survival guardrails against self-inflicted termination
        guardrail_penalty = 0.0
        if budget - action.cost <= 0 and action.expected_net_budget <= 0:
            guardrail_penalty -= 40.0
        if team_energy + action.energy_impact <= 0:
            guardrail_penalty -= 50.0

        total_score = (
            financial_score
            + hype_score
            + energy_score
            + crisis_mitigation_score
            + time_alignment_score
            + risk_score
            + balance_score
            + guardrail_penalty
        )

        return ActionEvaluation(
            action=action,
            total_score=round(total_score, 3),
            financial_score=round(financial_score, 3),
            hype_score=round(hype_score, 3),
            energy_score=round(energy_score, 3),
            crisis_mitigation_score=round(crisis_mitigation_score, 3),
            time_alignment_score=round(time_alignment_score, 3),
            risk_score=round(risk_score, 3),
            balance_score=round(balance_score, 3),
            guardrail_penalty=round(guardrail_penalty, 3),
        )

    def _build_situation_summary(
        self,
        budget: float,
        crowd_hype: float,
        team_energy: float,
        days_remaining: int,
        declining: List[str],
    ) -> str:
        """Build human-readable overview of current simulation state."""
        budget_status = (
            "CRITICAL"
            if budget <= self.config.critical_budget_threshold
            else "TIGHT"
            if budget <= self.config.warning_budget_threshold
            else "HEALTHY"
        )
        hype_status = (
            "CRITICAL"
            if crowd_hype <= self.config.critical_hype_threshold
            else "LOW"
            if crowd_hype <= self.config.warning_hype_threshold
            else "STRONG"
        )
        energy_status = (
            "CRITICAL"
            if team_energy <= self.config.critical_energy_threshold
            else "STRAINED"
            if team_energy <= self.config.warning_energy_threshold
            else "STABLE"
        )
        trend_note = (
            f" Simultaneous decline detected in: {', '.join(declining)}."
            if len(declining) >= 2
            else ""
        )
        return (
            f"T-{days_remaining} days to event. Budget is {budget_status} ({format_inr(budget)}), "
            f"Crowd Hype is {hype_status} ({crowd_hype:.1f}%), and Team Energy is "
            f"{energy_status} ({team_energy:.1f}%).{trend_note}"
        )

    def _build_selection_reason(
        self,
        best: ActionEvaluation,
        runner_up: Optional[ActionEvaluation],
        most_critical: str,
        crisis: Crisis,
        declining_count: int,
    ) -> str:
        """Generate a concise rationale explaining why the winning action scored highest."""
        drivers = []
        if best.financial_score >= 0.6:
            drivers.append(f"strong financial recovery (+{best.financial_score:.2f} pts)")
        if best.hype_score >= 0.6:
            drivers.append(f"crowd hype lift (+{best.hype_score:.2f} pts)")
        if best.energy_score >= 0.6:
            drivers.append(f"team energy restoration (+{best.energy_score:.2f} pts)")
        if best.crisis_mitigation_score > 0.1:
            drivers.append(
                f"high synergy against {crisis.name} (+{best.crisis_mitigation_score:.2f} pts)"
            )
        if best.balance_score >= 0.5:
            drivers.append(
                f"multi-resource stabilization across {max(2, declining_count)} stressed metrics "
                f"(+{best.balance_score:.2f} pts)"
            )
        if not drivers:
            drivers.append(f"highest composite utility ({best.total_score:.2f} pts)")

        margin_note = ""
        if runner_up is not None:
            margin = best.total_score - runner_up.total_score
            margin_note = (
                f" Outscored '{runner_up.action.name}' ({runner_up.total_score:.2f}) "
                f"by {margin:+.2f} pts."
            )

        return (
            f"Prioritizing {most_critical}, the agent selected '{best.action.name}' "
            f"(score {best.total_score:.2f}) due to {', '.join(drivers)}.{margin_note}"
        )
