"""Turn-based 15-day simulation engine managing state, drains, crises, and AI execution."""

from dataclasses import dataclass
import random
from typing import Any, Dict, List, Optional

import pandas as pd

from ai_agent import AIDecisionReport, AutonomousEventAgent
from config import DEFAULT_CONFIG, SimulationConfig, format_inr
from crisis_generator import Crisis, CrisisGenerator


@dataclass
class RoundLog:
    """Complete record of one executed simulation day."""

    round_number: int
    day_label: str
    days_remaining_after: int
    crisis: Crisis
    decision_report: AIDecisionReport
    action_succeeded: bool

    # Resource values before and after the round
    start_budget: float
    start_hype: float
    start_energy: float

    end_budget: float
    end_hype: float
    end_energy: float

    # Deltas for the round
    delta_budget: float
    delta_hype: float
    delta_energy: float

    # Action-only net deltas
    action_delta_budget: float
    action_delta_hype: float
    action_delta_energy: float

    termination_reason: Optional[str] = None


class SimulationEngine:
    """Manages the complete 15-day autonomous crisis simulation lifecycle."""

    def __init__(
        self,
        config: Optional[SimulationConfig] = None,
        seed: Optional[int] = None,
    ) -> None:
        self.config: SimulationConfig = config or DEFAULT_CONFIG
        self.seed = seed
        self._rng = random.Random(seed)
        self.crisis_generator = CrisisGenerator(seed=seed)
        self.agent = AutonomousEventAgent(self.config)

        # Live resource state
        self.budget: float = float(self.config.initial_budget)
        self.crowd_hype: float = float(self.config.initial_crowd_hype)
        self.team_energy: float = float(self.config.initial_team_energy)
        self.days_remaining: int = int(self.config.total_days)
        self.current_round: int = 0

        # Outcome & lifecycle flags
        self.is_game_over: bool = False
        self.outcome_status: str = "IN_PROGRESS"  # IN_PROGRESS | SUCCESS | BANKRUPTCY | BURNOUT
        self.outcome_message: str = ""

        # Historical tracking (Day 0 / initial point + each round)
        self.history: List[Dict[str, Any]] = [
            {
                "step": 0,
                "label": f"Start (T-{self.config.total_days})",
                "days_remaining": self.config.total_days,
                "budget": self.budget,
                "crowd_hype": self.crowd_hype,
                "team_energy": self.team_energy,
                "crisis": "None",
                "severity": "NONE",
                "action": "Initialisation",
            }
        ]
        self.logs: List[RoundLog] = []

    def reset(
        self,
        config: Optional[SimulationConfig] = None,
        seed: Optional[int] = None,
    ) -> None:
        """Reset simulation back to Day 15 initial conditions."""
        self.__init__(config=config or self.config, seed=seed if seed is not None else self.seed)

    def _clamp_resources(self) -> None:
        """Enforce hard resource boundaries."""
        self.budget = max(float(self.config.min_budget), float(round(self.budget)))
        self.crowd_hype = max(
            self.config.min_hype, min(self.config.max_hype, round(self.crowd_hype, 1))
        )
        self.team_energy = max(
            self.config.min_energy, min(self.config.max_energy, round(self.team_energy, 1))
        )

    def step_round(self) -> Optional[RoundLog]:
        """Execute exactly one round following the 10-step simulation sequence."""
        if self.is_game_over or self.days_remaining <= 0:
            return None

        # 1. Start the day
        self.current_round += 1
        start_budget = self.budget
        start_hype = self.crowd_hype
        start_energy = self.team_energy
        day_label = f"Day {self.current_round} (T-{self.days_remaining})"

        # 2. Apply passive resource drains
        self.budget -= self.config.passive_budget_drain
        self.crowd_hype -= self.config.passive_hype_drain
        self.team_energy -= self.config.passive_energy_drain
        self._clamp_resources()

        # 3. Generate a random crisis & apply its immediate impact
        crisis = self.crisis_generator.generate(days_remaining=self.days_remaining)
        self.budget += crisis.budget_impact
        self.crowd_hype += crisis.hype_impact
        self.team_energy += crisis.energy_impact
        self._clamp_resources()

        post_crisis_budget = self.budget
        post_crisis_hype = self.crowd_hype
        post_crisis_energy = self.team_energy

        # 4-6. AI analyzes current state, evaluates actions, and selects one autonomously
        previous_snapshot = {
            "budget": start_budget,
            "crowd_hype": start_hype,
            "team_energy": start_energy,
        }
        decision_report = self.agent.analyze_and_decide(
            budget=self.budget,
            crowd_hype=self.crowd_hype,
            team_energy=self.team_energy,
            days_remaining=self.days_remaining,
            crisis=crisis,
            previous_state=previous_snapshot,
        )

        # 7. Apply action effects
        action = decision_report.selected_action
        success_roll = self._rng.random()
        action_succeeded = success_roll <= action.success_probability

        if action_succeeded:
            gain_multiplier = 1.0
            outcome_tag = "FULL SUCCESS"
        else:
            gain_multiplier = 0.45
            outcome_tag = "PARTIAL MITIGATION"

        raw_budget_gain = action.budget_impact * gain_multiplier
        net_action_budget = raw_budget_gain - action.cost
        net_action_hype = (
            action.hype_impact * gain_multiplier
            if action.hype_impact > 0
            else action.hype_impact
        )
        net_action_energy = (
            action.energy_impact * (0.50 if not action_succeeded else 1.0)
            if action.energy_impact > 0
            else action.energy_impact
        )

        # 8. Update resource values & decrement days remaining
        self.budget += net_action_budget
        self.crowd_hype += net_action_hype
        self.team_energy += net_action_energy
        self._clamp_resources()

        action_delta_budget = self.budget - post_crisis_budget
        action_delta_hype = round(self.crowd_hype - post_crisis_hype, 1)
        action_delta_energy = round(self.team_energy - post_crisis_energy, 1)

        decision_report.actual_outcome = (
            f"[{outcome_tag}] Budget {format_inr(action_delta_budget)} "
            f"(gross return {format_inr(raw_budget_gain)} - cost {format_inr(action.cost)}), "
            f"Crowd Hype {action_delta_hype:+.1f}%, Team Energy {action_delta_energy:+.1f}%."
        )

        self.days_remaining = max(0, self.days_remaining - 1)

        # 10. Check termination conditions
        termination_reason: Optional[str] = None
        if self.budget <= self.config.min_budget:
            self.is_game_over = True
            self.outcome_status = "BANKRUPTCY"
            self.outcome_message = "BANKRUPTCY: The event has run out of financial resources."
            termination_reason = "BANKRUPTCY"
        elif self.team_energy <= self.config.min_energy:
            self.is_game_over = True
            self.outcome_status = "BURNOUT"
            self.outcome_message = "BURNOUT: The event team has exhausted its energy."
            termination_reason = "BURNOUT"
        elif self.days_remaining == 0:
            self.is_game_over = True
            self.outcome_status = "SUCCESS"
            self.outcome_message = "EVENT SUCCESSFULLY EXECUTED!"
            termination_reason = "SUCCESS"

        # 9. Record activity log & telemetry snapshot
        round_log = RoundLog(
            round_number=self.current_round,
            day_label=day_label,
            days_remaining_after=self.days_remaining,
            crisis=crisis,
            decision_report=decision_report,
            action_succeeded=action_succeeded,
            start_budget=start_budget,
            start_hype=start_hype,
            start_energy=start_energy,
            end_budget=self.budget,
            end_hype=self.crowd_hype,
            end_energy=self.team_energy,
            delta_budget=self.budget - start_budget,
            delta_hype=round(self.crowd_hype - start_hype, 1),
            delta_energy=round(self.team_energy - start_energy, 1),
            action_delta_budget=action_delta_budget,
            action_delta_hype=action_delta_hype,
            action_delta_energy=action_delta_energy,
            termination_reason=termination_reason,
        )
        self.logs.append(round_log)

        self.history.append(
            {
                "step": self.current_round,
                "label": f"Day {self.current_round}",
                "days_remaining": self.days_remaining,
                "budget": self.budget,
                "crowd_hype": self.crowd_hype,
                "team_energy": self.team_energy,
                "crisis": crisis.name,
                "severity": crisis.severity,
                "action": action.name,
            }
        )
        return round_log

    def run_to_completion(self) -> List[RoundLog]:
        """Run the simulation autonomously until Day 0 or game over."""
        while not self.is_game_over and self.days_remaining > 0:
            self.step_round()
        return self.logs

    def get_history_dataframe(self) -> pd.DataFrame:
        """Return resource trajectory history as a Pandas DataFrame."""
        return pd.DataFrame(self.history)

    def get_activity_log_dataframe(self) -> pd.DataFrame:
        """Return the chronological round activity log as a Pandas DataFrame."""
        rows = []
        for entry in self.logs:
            rows.append(
                {
                    "Day": entry.round_number,
                    "Days Left": entry.days_remaining_after,
                    "Crisis": entry.crisis.name,
                    "Severity": entry.crisis.severity,
                    "AI-Selected Action": entry.decision_report.selected_action.name,
                    "Action Explanation": entry.decision_report.reason_for_selection,
                    "Budget After (₹)": int(round(entry.end_budget)),
                    "Crowd Hype After (%)": round(entry.end_hype, 1),
                    "Team Energy After (%)": round(entry.end_energy, 1),
                }
            )
        return pd.DataFrame(rows)
