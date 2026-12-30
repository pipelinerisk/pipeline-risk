"""Unit tests verifying baseline equations of MuhlbauerRiskEngine."""

import math
import warnings

from physics_qra import MuhlbauerRiskEngine


def test_baseline_segment_001():
    pipe = MuhlbauerRiskEngine(
        segment_name="Baseline_Seg_001",
        diameter_in=20.0,
        wall_thk_in=0.375,
        smys_psi=60000,
        pressure_psi=900,
        intent="Integrity",
    )
    assert math.isclose(pipe.critical_wall_thickness(), 0.15, rel_tol=1e-9)

    ttf_rem, p_corr = pipe.calculate_corrosion_ttf_and_fof(40, 0.010, 0.80)
    assert math.isclose(ttf_rem, 72.5, rel_tol=1e-6)

    p_tp = pipe.calculate_fof_third_party(0.5, 0.90, 0.85, 0.98)
    total_fof = pipe.combine_fof(p_tp, p_corr)
    assert math.isclose(total_fof, 0.01600253, rel_tol=1e-4)

    cof = pipe.calculate_hazard_zone_cof(10000, 0.25, 200000, 0.001)
    assert math.isclose(cof, 500000.0, rel_tol=1e-9)


def test_zero_net_exposure_returns_infinite_ttf():
    pipe = MuhlbauerRiskEngine("Zero_Corr", 20.0, 0.375, 60000, 900)
    ttf_rem, fof = pipe.calculate_corrosion_ttf_and_fof(25, 0.010, 1.0)
    assert math.isinf(ttf_rem)
    assert fof == 0.0


def test_non_positive_ttf_warns_and_floors_to_0_1():
    pipe = MuhlbauerRiskEngine("Vintage", 16.0, 0.250, 42000, 600)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        ttf_rem, fof = pipe.calculate_corrosion_ttf_and_fof(60, 0.020, 0.50)
    assert ttf_rem == 0.1
    assert fof > 0.99
    assert len(caught) == 1


def test_integrity_p50_strategy_conflict_warning():
    pipe = MuhlbauerRiskEngine("Audit_Test", 24.0, 0.500, 65000, 1000, intent="Integrity")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        pipe.log_input("Corrosion", 0.008, "P50", "Median ILI estimate")
    assert len(caught) == 1
    assert "Strategy Conflict" in str(caught[0].message)
