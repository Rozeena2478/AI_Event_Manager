"""Strategic action library defining all available AI event-management actions."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class StrategicAction:
    """Represents a strategic intervention the AI agent can execute."""

    id: str
    name: str
    category: str  # financial, marketing, team, operations, balanced
    description: str
    cost: int
    budget_impact: int  # Gross positive financial return/savings BEFORE subtracting cost
    hype_impact: float
    energy_impact: float
    success_probability: float
    crisis_synergies: Dict[str, float] = field(default_factory=dict)

    @property
    def expected_net_budget(self) -> float:
        """Expected net budget change accounting for upfront cost and success probability."""
        expected_return = self.budget_impact * (
            self.success_probability + 0.45 * (1.0 - self.success_probability)
        )
        return expected_return - self.cost

    @property
    def expected_hype(self) -> float:
        """Probability-adjusted expected crowd hype change."""
        if self.hype_impact <= 0:
            return self.hype_impact
        return self.hype_impact * (
            self.success_probability + 0.45 * (1.0 - self.success_probability)
        )

    @property
    def expected_energy(self) -> float:
        """Probability-adjusted expected team energy change."""
        if self.energy_impact <= 0:
            return self.energy_impact
        return self.energy_impact * (
            self.success_probability + 0.50 * (1.0 - self.success_probability)
        )


ACTION_LIBRARY: List[StrategicAction] = [
    StrategicAction(
        id="emergency_sponsorship_campaign",
        name="Emergency Sponsorship Campaign",
        category="financial",
        description=(
            "Pitch urgent co-sponsorship tiers and VIP branding bundles to local "
            "businesses and alumni networks to inject immediate capital."
        ),
        cost=0,
        budget_impact=18500,
        hype_impact=2.0,
        energy_impact=-3.0,
        success_probability=0.82,
        crisis_synergies={
            "title_sponsor_withdraws": 1.65,
            "vendor_increases_prices": 1.25,
            "celebrity_guest_cancels": 1.15,
        },
    ),
    StrategicAction(
        id="launch_promotional_campaign",
        name="Launch Promotional Campaign",
        category="marketing",
        description=(
            "Deploy campus ambassadors, teaser reels, and targeted local ads to "
            "rapidly rebuild excitement and attendee sign-ups."
        ),
        cost=7000,
        budget_impact=5500,
        hype_impact=16.0,
        energy_impact=-2.0,
        success_probability=0.86,
        crisis_synergies={
            "ticket_sales_stagnate": 1.55,
            "competitor_major_event": 1.50,
            "celebrity_guest_cancels": 1.35,
        },
    ),
    StrategicAction(
        id="introduce_discounted_ticket_offers",
        name="Introduce Discounted Ticket Offers",
        category="marketing",
        description=(
            "Release limited-time group passes and early-bird flash discounts to "
            "boost conversion volume and word-of-mouth buzz."
        ),
        cost=1500,
        budget_impact=9500,
        hype_impact=12.0,
        energy_impact=-1.0,
        success_probability=0.88,
        crisis_synergies={
            "ticket_sales_stagnate": 1.60,
            "competitor_major_event": 1.45,
            "title_sponsor_withdraws": 1.15,
        },
    ),
    StrategicAction(
        id="negotiate_with_vendors",
        name="Negotiate with Vendors",
        category="financial",
        description=(
            "Renegotiate payment milestones, bulk bundles, and penalty waivers "
            "with suppliers to lower overhead and recover cash flow."
        ),
        cost=0,
        budget_impact=12000,
        hype_impact=0.0,
        energy_impact=-2.0,
        success_probability=0.85,
        crisis_synergies={
            "vendor_increases_prices": 1.70,
            "food_supplier_fails": 1.30,
            "main_stage_equipment_failure": 1.20,
        },
    ),
    StrategicAction(
        id="replace_failed_equipment",
        name="Replace Failed Equipment",
        category="operations",
        description=(
            "Bring in certified backup AV, lighting, and generator units to "
            "guarantee seamless stage production and reassure stakeholders."
        ),
        cost=8500,
        budget_impact=2500,
        hype_impact=10.0,
        energy_impact=4.0,
        success_probability=0.92,
        crisis_synergies={
            "main_stage_equipment_failure": 1.80,
            "power_supply_interruption": 1.75,
        },
    ),
    StrategicAction(
        id="organise_team_recovery_day",
        name="Organise Team Recovery Day",
        category="team",
        description=(
            "Pause non-essential tasks, rotate shifts, provide wellness meals, "
            "and reset team workload to prevent burnout."
        ),
        cost=1500,
        budget_impact=0,
        hype_impact=-1.0,
        energy_impact=22.0,
        success_probability=0.95,
        crisis_synergies={
            "key_team_member_quits": 1.50,
            "sudden_heavy_rain": 1.15,
        },
    ),
    StrategicAction(
        id="recruit_temporary_volunteers",
        name="Recruit Temporary Volunteers",
        category="team",
        description=(
            "Onboard trained student/community volunteers to take over logistics, "
            "registration, and stage support from exhausted core staff."
        ),
        cost=1000,
        budget_impact=1500,
        hype_impact=3.0,
        energy_impact=16.0,
        success_probability=0.90,
        crisis_synergies={
            "key_team_member_quits": 1.75,
            "transportation_disruption": 1.30,
            "food_supplier_fails": 1.20,
        },
    ),
    StrategicAction(
        id="arrange_alternative_venue_protection",
        name="Arrange Alternative Venue Protection",
        category="operations",
        description=(
            "Install weatherproof canopies, drainage matting, and shuttle "
            "contingencies so the event remains safe and comfortable."
        ),
        cost=7500,
        budget_impact=3000,
        hype_impact=9.0,
        energy_impact=5.0,
        success_probability=0.90,
        crisis_synergies={
            "sudden_heavy_rain": 1.85,
            "transportation_disruption": 1.60,
            "power_supply_interruption": 1.25,
        },
    ),
    StrategicAction(
        id="launch_social_media_engagement",
        name="Launch Social Media Engagement Campaign",
        category="marketing",
        description=(
            "Run live creator Q&As, transparent community updates, and interactive "
            "polls to turn online conversation back in the event's favour."
        ),
        cost=2500,
        budget_impact=3500,
        hype_impact=13.0,
        energy_impact=1.0,
        success_probability=0.87,
        crisis_synergies={
            "social_media_controversy": 1.85,
            "celebrity_guest_cancels": 1.45,
            "competitor_major_event": 1.35,
        },
    ),
    StrategicAction(
        id="emergency_cost_cutting_measures",
        name="Introduce Emergency Cost-Cutting Measures",
        category="financial",
        description=(
            "Trim non-core decor, defer optional perks, and lock strict spend "
            "caps to immediately preserve cash reserves."
        ),
        cost=0,
        budget_impact=15000,
        hype_impact=-3.0,
        energy_impact=-2.0,
        success_probability=0.94,
        crisis_synergies={
            "title_sponsor_withdraws": 1.45,
            "vendor_increases_prices": 1.40,
        },
    ),
    StrategicAction(
        id="arrange_backup_suppliers",
        name="Arrange Backup Suppliers",
        category="operations",
        description=(
            "Activate pre-vetted standby caterers, logistics vans, and modular "
            "equipment vendors to eliminate single-point supply failures."
        ),
        cost=4500,
        budget_impact=4000,
        hype_impact=7.0,
        energy_impact=6.0,
        success_probability=0.91,
        crisis_synergies={
            "food_supplier_fails": 1.85,
            "transportation_disruption": 1.55,
            "vendor_increases_prices": 1.35,
        },
    ),
    StrategicAction(
        id="balanced_recovery_strategy",
        name="Organise a Balanced Recovery Strategy",
        category="balanced",
        description=(
            "Coordinate a cross-functional stabilisation sprint combining lean "
            "micro-sponsorships, transparent audience updates, and workload relief."
        ),
        cost=0,
        budget_impact=7500,
        hype_impact=7.0,
        energy_impact=10.0,
        success_probability=0.92,
        crisis_synergies={
            "social_media_controversy": 1.25,
            "celebrity_guest_cancels": 1.25,
            "sudden_heavy_rain": 1.20,
            "power_supply_interruption": 1.20,
        },
    ),
]


def get_affordable_actions(current_budget: float) -> List[StrategicAction]:
    """Return only actions whose upfront cost does not exceed available budget."""
    return [action for action in ACTION_LIBRARY if action.cost <= current_budget]
