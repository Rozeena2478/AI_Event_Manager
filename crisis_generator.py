"""Random crisis generator with 12 distinct event management crisis scenarios."""

from dataclasses import dataclass
import random
from typing import List, Optional


@dataclass(frozen=True)
class Crisis:
    """Represents a single crisis event affecting event resources."""

    id: str
    name: str
    description: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    category: str  # financial, technical, weather, marketing, team, operations, pr, logistics
    budget_impact: int
    hype_impact: float
    energy_impact: float


CRISIS_CATALOG: List[Crisis] = [
    Crisis(
        id="title_sponsor_withdraws",
        name="Title Sponsor Withdraws",
        description=(
            "The primary title sponsor unexpectedly pulls funding due to internal "
            "restructuring, leaving an immediate cash-flow gap and shaking confidence."
        ),
        severity="CRITICAL",
        category="financial",
        budget_impact=-16000,
        hype_impact=-10.0,
        energy_impact=-7.0,
    ),
    Crisis(
        id="main_stage_equipment_failure",
        name="Main Stage Equipment Failure",
        description=(
            "The primary sound rig and LED stage truss fail inspection, requiring "
            "urgent repairs or replacement before scheduled rehearsals."
        ),
        severity="HIGH",
        category="technical",
        budget_impact=-11000,
        hype_impact=-8.0,
        energy_impact=-8.0,
    ),
    Crisis(
        id="sudden_heavy_rain",
        name="Sudden Heavy Rain",
        description=(
            "Unseasonal torrential rain floods the open-air venue perimeter and "
            "threatens outdoor stalls and attendee comfort."
        ),
        severity="HIGH",
        category="weather",
        budget_impact=-8500,
        hype_impact=-11.0,
        energy_impact=-9.0,
    ),
    Crisis(
        id="ticket_sales_stagnate",
        name="Ticket Sales Stagnate",
        description=(
            "Pre-event registrations plateau sharply mid-campaign, reducing "
            "projected gate revenue and dampening campus buzz."
        ),
        severity="MEDIUM",
        category="marketing",
        budget_impact=-4500,
        hype_impact=-11.0,
        energy_impact=-3.0,
    ),
    Crisis(
        id="key_team_member_quits",
        name="Key Team Member Quits",
        description=(
            "The operations lead resigns unexpectedly under pressure, forcing "
            "remaining coordinators to absorb critical logistics duties."
        ),
        severity="HIGH",
        category="team",
        budget_impact=-2500,
        hype_impact=-4.0,
        energy_impact=-15.0,
    ),
    Crisis(
        id="celebrity_guest_cancels",
        name="Celebrity Guest Cancels",
        description=(
            "The headlining performer cancels their appearance due to scheduling "
            "conflicts, sparking disappointment across ticket holders."
        ),
        severity="CRITICAL",
        category="marketing",
        budget_impact=-7000,
        hype_impact=-16.0,
        energy_impact=-8.0,
    ),
    Crisis(
        id="competitor_major_event",
        name="Competitor Announces a Major Event",
        description=(
            "A rival university/startup unveils a competing flagship festival on "
            "the same weekend with aggressive promotional giveaways."
        ),
        severity="MEDIUM",
        category="marketing",
        budget_impact=-3000,
        hype_impact=-10.0,
        energy_impact=-4.0,
    ),
    Crisis(
        id="vendor_increases_prices",
        name="Vendor Increases Prices",
        description=(
            "Core staging and lighting vendors invoke surge clauses, demanding "
            "significantly higher rates for final setup."
        ),
        severity="MEDIUM",
        category="financial",
        budget_impact=-9000,
        hype_impact=-2.0,
        energy_impact=-5.0,
    ),
    Crisis(
        id="transportation_disruption",
        name="Transportation Disruption",
        description=(
            "City transit strikes and route blockades delay equipment delivery "
            "and raise concerns about attendee commute accessibility."
        ),
        severity="LOW",
        category="logistics",
        budget_impact=-3000,
        hype_impact=-5.0,
        energy_impact=-5.0,
    ),
    Crisis(
        id="food_supplier_fails",
        name="Food Supplier Fails to Deliver",
        description=(
            "The primary catering partner defaults on their agreement, leaving "
            "hospitality zones and VIP lounges without confirmed service."
        ),
        severity="HIGH",
        category="operations",
        budget_impact=-6500,
        hype_impact=-7.0,
        energy_impact=-9.0,
    ),
    Crisis(
        id="social_media_controversy",
        name="Social Media Controversy",
        description=(
            "A misconstrued promotional post triggers viral backlash online, "
            "requiring rapid reputation management and community outreach."
        ),
        severity="HIGH",
        category="pr",
        budget_impact=-2500,
        hype_impact=-14.0,
        energy_impact=-7.0,
    ),
    Crisis(
        id="power_supply_interruption",
        name="Power Supply Interruption",
        description=(
            "Local grid instability causes repeated voltage drops at the venue, "
            "halting stage setup and stressing technical crews."
        ),
        severity="LOW",
        category="technical",
        budget_impact=-3500,
        hype_impact=-4.0,
        energy_impact=-6.0,
    ),
]


class CrisisGenerator:
    """Generates random crisis events using Python's random module."""

    def __init__(self, seed: Optional[int] = None, avoid_immediate_repeat: bool = True) -> None:
        self._rng = random.Random(seed)
        self._avoid_immediate_repeat = avoid_immediate_repeat
        self._last_crisis_id: Optional[str] = None
        self._severity_weights = {
            "LOW": 1.35,
            "MEDIUM": 1.25,
            "HIGH": 0.95,
            "CRITICAL": 0.65,
        }

    def generate(self, days_remaining: Optional[int] = None) -> Crisis:
        """Select a crisis scenario randomly, weighted slightly by severity."""
        candidates = CRISIS_CATALOG
        if self._avoid_immediate_repeat and self._last_crisis_id and len(candidates) > 1:
            candidates = [c for c in candidates if c.id != self._last_crisis_id]

        weights = []
        for crisis in candidates:
            w = self._severity_weights.get(crisis.severity, 1.0)
            # Slightly higher tension in the middle/late stretch, gentler on day 15
            if days_remaining is not None and days_remaining >= 14 and crisis.severity == "CRITICAL":
                w *= 0.6
            weights.append(w)

        chosen = self._rng.choices(candidates, weights=weights, k=1)[0]
        self._last_crisis_id = chosen.id
        return chosen
