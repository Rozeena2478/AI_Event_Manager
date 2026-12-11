"""Configuration constants and simulation settings for AI Event Manager."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    """Immutable configuration parameters for a 15-day simulation run."""

    initial_budget: int = 100_000
    initial_crowd_hype: float = 50.0
    initial_team_energy: float = 100.0
    total_days: int = 15

    # Default passive daily drains
    passive_budget_drain: int = 3_000
    passive_hype_drain: float = 2.0
    passive_energy_drain: float = 5.0

    # Resource bounds
    min_budget: int = 0
    min_hype: float = 0.0
    max_hype: float = 100.0
    min_energy: float = 0.0
    max_energy: float = 100.0

    # Critical and warning thresholds for AI prioritization
    critical_budget_threshold: int = 20_000
    warning_budget_threshold: int = 45_000
    healthy_budget_reference: int = 100_000

    critical_hype_threshold: float = 25.0
    warning_hype_threshold: float = 45.0

    critical_energy_threshold: float = 25.0
    warning_energy_threshold: float = 45.0


DEFAULT_CONFIG = SimulationConfig()

SEVERITY_WEIGHTS = {
    "LOW": 0.85,
    "MEDIUM": 1.05,
    "HIGH": 1.30,
    "CRITICAL": 1.60,
}

SEVERITY_COLORS = {
    "LOW": "#38bdf8",
    "MEDIUM": "#f59e0b",
    "HIGH": "#fb7185",
    "CRITICAL": "#ef4444",
}

PERFORMANCE_TIERS = [
    (90, "EXCEPTIONAL"),
    (75, "EXCELLENT"),
    (60, "GOOD"),
    (40, "NEEDS IMPROVEMENT"),
    (0, "POOR"),
]


def format_inr(amount: float) -> str:
    """Format an integer or float amount in Indian Rupee notation (e.g., ₹1,00,000)."""
    rounded = int(round(amount))
    sign = "-" if rounded < 0 else ""
    num_str = str(abs(rounded))
    if len(num_str) <= 3:
        return f"{sign}₹{num_str}"
    last_three = num_str[-3:]
    rest = num_str[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    formatted_rest = ",".join(reversed(groups))
    return f"{sign}₹{formatted_rest},{last_three}"
