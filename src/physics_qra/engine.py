"""Core physics-based QRA engine implementing the Muhlbauer Definitive Approach.

Uses the Exposure-Mitigation-Resistance (EMR) framework for Frequency of Failure (FoF)
and the four-factor dimensional Hazard Zone method for Consequence of Failure (CoF).
"""

from __future__ import annotations

import math
import warnings
from typing import Dict, Tuple


class MuhlbauerRiskEngine:
    """Baseline Pipeline Risk Engine (Muhlbauer Definitive Approach).

    Logic: Exposure-Mitigation-Resistance (EMR)
    Consequence: Four-Factor Dimensional Hazard Zone (USD)
    """

    def __init__(
        self,
        segment_name: str,
        diameter_in: float,
        wall_thk_in: float,
        smys_psi: float,
        pressure_psi: float,
        intent: str = "Integrity",
    ) -> None:
        self.name = segment_name
        self.d = diameter_in
        self.t_initial = wall_thk_in
        self.smys = smys_psi
        self.p = pressure_psi
        self.intent = intent  # "Integrity" (P95+/P99+) or "Strategic" (P50)
        self.audit_log: Dict[str, Dict[str, object]] = {}

    def log_input(
        self,
        category: str,
        value: object,
        percentile: str,
        justification: str,
    ) -> None:
        """Record an assessment input and warn on Integrity vs. P50 strategy conflicts."""
        self.audit_log[category] = {
            "value": value,
            "percentile": percentile,
            "justification": justification,
        }
        if self.intent == "Integrity" and "P50" in percentile:
            warnings.warn(
                f"Strategy Conflict: Using P50 for {category} in an Integrity assessment "
                "may underestimate risk."
            )

    def critical_wall_thickness(self) -> float:
        """Return Barlow critical wall thickness t_crit = (P * D) / (2 * SMYS) in inches."""
        return (self.p * self.d) / (2.0 * self.smys)

    def calculate_corrosion_ttf_and_fof(
        self,
        age_yrs: float,
        corrosion_rate_ipy: float,
        mitigation_eff: float,
        beta: float = 4.0,
    ) -> Tuple[float, float]:
        """Calculate remaining Time to Failure (years) and annual Failure Frequency (FoF).

        TTF = Resistance / (Exposure * (1 - Mitigation))
        """
        t_crit = self.critical_wall_thickness()
        resistance_remaining = self.t_initial - t_crit
        net_exposure = corrosion_rate_ipy * (1.0 - mitigation_eff)

        if net_exposure > 0.0:
            ttf_total = resistance_remaining / net_exposure
            ttf_remaining = ttf_total - age_yrs

            eta = ttf_total  # Characteristic life
            fof_at_age = 0.0

            if eta <= 0.0:
                if age_yrs > 0.0:
                    fof_at_age = 1.0
            else:
                try:
                    fof_at_age = 1.0 - math.exp(-((age_yrs / eta) ** beta))
                except OverflowError:
                    fof_at_age = 0.99

            if ttf_remaining <= 0.0:
                warnings.warn(
                    f"[{self.name}] TTF Remaining calculated as {ttf_remaining:.1f} years. "
                    "Adjusting to 0.1 years for display/reporting. Note: A TTF of 0.0 years "
                    "often implies insufficient recent inspection data. Consider updating "
                    "inspection records or taking credit for non-leaking segments "
                    "(Barlow formula at NOP)."
                )
                ttf_remaining = 0.1
        else:
            ttf_remaining = float("inf")
            fof_at_age = 0.0

        return max(ttf_remaining, 0.0), max(fof_at_age, 0.0)

    def calculate_fof_third_party(
        self,
        activity_km_yr: float,
        general_mitigation_eff: float,
        tp_mitigation_eff: float,
        resistance_prob: float,
    ) -> float:
        """Calculate random-threat FoF with two layered mitigation factors."""
        return (
            activity_km_yr
            * (1.0 - general_mitigation_eff)
            * (1.0 - tp_mitigation_eff)
            * (1.0 - resistance_prob)
        )

    @staticmethod
    def combine_fof(*frequencies: float) -> float:
        """Combine independent threat frequencies: 1 - prod(1 - f_i)."""
        survival = 1.0
        for freq in frequencies:
            survival *= 1.0 - freq
        return 1.0 - survival

    def calculate_hazard_zone_cof(
        self,
        spill_vol_ft3: float,
        spread_factor: float,
        cost_per_unit: float,
        receptor_density: float,
    ) -> float:
        """Calculate physical Hazard Zone Consequence of Failure in USD."""
        impact_area_ft2 = spill_vol_ft3 * spread_factor
        total_receptors = impact_area_ft2 * receptor_density
        return total_receptors * cost_per_unit
