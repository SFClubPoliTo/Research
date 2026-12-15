"""Unit tests for fcff v0.7 (G2, D07). Run from the repo root: python -m pytest tests -q"""

import numpy as np
import pytest

from src.fcff.assumptions import (ASSUMPTIONS_V0, M_SCENARIO, PARAMS_V0, S_INF,
                                  S_INF_SENSITIVITY, scenario_assumptions)
from src.fcff.model import K_GUIDE, build_params, convergence_path, fcff, growth_path


def example_params():
    """Invented numbers of the D02 example (growth years)."""
    return {"margine": [0.15] * 10, "aliquota": [0.20] * 10,
            "da": [0.04] * 5, "capex": [0.05] * 5, "nwc": [0.10] * 5,
            "rr_inf": 0.10, "k": 0.5}


def example_paths():
    return np.array([[104, 108, 112, 116, 120, 124, 128, 132, 136, 140],
                     [102, 104, 106, 108, 110, 112, 114, 116, 118, 120]],
                    dtype=float)


def test_d02_example_table():
    nopat, reinv, flow = fcff(example_paths(), 100.0, example_params())
    expected = np.array([
        # NOPAT, Reinv, FCFF for years 1-3, path 1 then path 2
        [[12.48, 1.44, 11.04], [12.96, 1.48, 11.48], [13.44, 1.52, 11.92]],
        [[12.24, 1.22, 11.02], [12.48, 1.24, 11.24], [12.72, 1.26, 11.46]],
    ])
    got = np.stack([nopat[:, :3], reinv[:, :3], flow[:, :3]], axis=-1)
    np.testing.assert_allclose(got, expected, atol=1e-9)


def test_identity_fcff_equals_nopat_minus_reinvestment():
    nopat, reinv, flow = fcff(example_paths(), 100.0, example_params())
    np.testing.assert_allclose(flow, nopat - reinv, atol=1e-12)


def test_transition_follows_arm_recursion_from_each_path_rr5():
    nopat, reinv, _ = fcff(example_paths(), 100.0, example_params())
    rr = reinv / nopat
    # path 1 grows faster than path 2: different starting rates
    assert rr[0, 4] != pytest.approx(rr[1, 4])
    for t in range(5, 10):
        expected = rr[:, t - 1] + 0.5 * (0.10 - rr[:, t - 1])
        np.testing.assert_allclose(rr[:, t], expected, atol=1e-12)


def test_year_10_keeps_1_32_of_the_gap_on_every_path():
    paths = 100.0 * np.cumprod(np.full((3, 10), [[1.00], [1.04], [1.10]]),
                               axis=1)
    nopat, reinv, _ = fcff(paths, 100.0, example_params())
    rr5, rr10 = reinv[:, 4] / nopat[:, 4], reinv[:, 9] / nopat[:, 9]
    np.testing.assert_allclose(rr10 - 0.10, (rr5 - 0.10) / 32, atol=1e-12)


def test_k_equal_1_reaches_rr_inf_at_year_6():
    p = dict(example_params(), k=1.0)
    nopat, reinv, _ = fcff(example_paths(), 100.0, p)
    np.testing.assert_allclose(reinv[:, 5:] / nopat[:, 5:], 0.10, atol=1e-12)


def test_output_shape_matches_input():
    paths = np.full((7, 10), 95.0)
    for out in fcff(paths, 93.925, PARAMS_V0):
        assert out.shape == (7, 10)


@pytest.mark.parametrize("bad_paths", [
    np.zeros((2, 10)),
    -np.ones((2, 10)),
    np.full((2, 10), np.nan),
    np.ones(10),
    np.ones((2, 9)),
])
def test_invalid_revenues_raise(bad_paths):
    with pytest.raises(ValueError):
        fcff(bad_paths, 100.0, example_params())


@pytest.mark.parametrize("base", [0.0, -1.0, float("nan")])
def test_invalid_base_revenue_raises(base):
    with pytest.raises(ValueError):
        fcff(example_paths(), base, example_params())


@pytest.mark.parametrize("tax", [-0.01, 1.01])
def test_tax_outside_unit_interval_raises(tax):
    p = example_params()
    p["aliquota"] = [tax] * 10
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


@pytest.mark.parametrize("name", ["margine", "aliquota", "da", "capex",
                                  "nwc", "rr_inf", "k"])
def test_missing_parameter_raises(name):
    p = example_params()
    del p[name]
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


@pytest.mark.parametrize("name", ["margine", "da", "nwc"])
def test_wrong_length_raises(name):
    p = example_params()
    p[name] = list(p[name]) + [0.1]
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), [0.1, 0.1]])
def test_invalid_rr_inf_raises(bad):
    p = example_params()
    p["rr_inf"] = bad
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


@pytest.mark.parametrize("bad", [0.0, -0.5, 1.5, float("nan")])
def test_invalid_k_raises(bad):
    p = example_params()
    p["k"] = bad
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


def test_old_reinv_rate_key_alone_raises():
    p = example_params()
    del p["rr_inf"]
    p["reinv_rate"] = [0.10] * 5
    with pytest.raises(ValueError, match="rr_inf"):
        fcff(example_paths(), 100.0, p)


def test_non_positive_year5_nopat_raises():
    p = example_params()
    p["margine"] = [0.15] * 4 + [0.0] + [0.15] * 5
    with pytest.raises(ValueError):
        fcff(example_paths(), 100.0, p)


def test_negative_fcff_is_not_clipped():
    p = example_params()
    p["capex"] = [0.50] * 5
    _, _, flow = fcff(example_paths(), 100.0, p)
    assert np.all(flow[:, :5] < 0)


def test_convergence_path_halves_the_gap():
    np.testing.assert_allclose(convergence_path(0.10, 0.20),
                               [0.15, 0.175, 0.1875, 0.19375, 0.196875])
    np.testing.assert_allclose(convergence_path(0.10, 0.20, k=1.0), [0.20] * 5)
    with pytest.raises(ValueError):
        convergence_path(0.10, 0.20, k=0.0)


def test_growth_path_matches_g1_scenarios():
    """Base scenario of PEP_scenari.xlsx: 2031-35 growth and revenue 2035."""
    w_na = 55.725 / 93.925
    g_base = 0.5 * 0.0386 + 0.5 * (w_na * 0.01 + (1 - w_na) * 0.06)
    g = growth_path([g_base] * 5, 0.025)
    np.testing.assert_allclose(g[5:], [0.0297, 0.0274, 0.0262, 0.0256, 0.0253],
                               atol=5e-5)
    assert 93.925 * np.prod(1 + g) == pytest.approx(127.015, abs=0.02)
    with pytest.raises(ValueError):
        growth_path([0.03] * 4, 0.025)


def test_d19_params_are_real():
    assert PARAMS_V0["status"] == "real"
    assert PARAMS_V0["k"] == K_GUIDE == 0.5


def test_v0_year_10_is_1_32_of_the_gap_from_maturity():
    a = ASSUMPTIONS_V0
    m5, tau5 = a["m_growth"][-1], a["tau_growth"][-1]
    assert PARAMS_V0["margine"][9] == pytest.approx(
        a["m_inf"] + (m5 - a["m_inf"]) / 32)
    assert PARAMS_V0["aliquota"][9] == pytest.approx(
        a["tau_inf"] + (tau5 - a["tau_inf"]) / 32)
    assert PARAMS_V0["rr_inf"] == pytest.approx(
        a["g_inf"] / (a["w_inf"] + a["s_inf"]))


def test_v0_deterministic_reference_path():
    """sigma = 0 path: 4% for years 1-5, then Arm recursion (k = 0.5) toward
    g_inf = 2.5%. Values computed independently with a plain-Python loop."""
    a = ASSUMPTIONS_V0
    R = a["ricavo_base"] * np.cumprod(1 + growth_path([0.04] * 5, a["g_inf"]))
    nopat, reinv, flow = fcff(R[None, :], a["ricavo_base"], PARAMS_V0)
    # v0.7: base margins of G1's D10 V3 (15.37% -> 15.35% in 2030, m_inf 15.3%)
    expected_fcff = [10.3266, 10.7347, 11.1589, 11.5998, 12.0582,
                     11.2127, 10.9104, 10.8859, 11.0061, 11.2034]
    np.testing.assert_allclose(flow[0], expected_fcff, atol=1e-3)
    assert nopat[0, 0] == pytest.approx(12.1638, abs=1e-3)
    assert reinv[0, 9] == pytest.approx(4.6607, abs=1e-3)
    assert reinv[0, 4] / nopat[0, 4] == pytest.approx(0.1513, abs=1e-4)
    assert reinv[0, 9] / nopat[0, 9] == pytest.approx(0.2938, abs=1e-4)


def test_scenario_margins_match_g1_d10_v3():
    """D10 V3 (sheet Scenari): years 6-10 of G1's file use the same Arm
    recursion, so build_params must reproduce G1's 2031 and 2035 cells."""
    g1 = {"bear": (0.13874523689113655, 0.13804657730569603),
          "base": (0.15324523689113656, 0.15301532730569606),
          "growth": (0.15974523689113657, 0.15998407730569603)}
    for name, (m2031, m2035) in g1.items():
        p = build_params(scenario_assumptions(name))
        assert p["margine"][5] == pytest.approx(m2031, abs=1e-12)
        assert p["margine"][9] == pytest.approx(m2035, abs=1e-12)
    assert ASSUMPTIONS_V0["m_inf"] == M_SCENARIO["base"]["m_inf"] == 0.153
    with pytest.raises(ValueError):
        scenario_assumptions("bull")


def test_spread_sensitivity_overrides_scenario_spread():
    a = scenario_assumptions("base", S_INF_SENSITIVITY)
    assert a["s_inf"] == 0.05
    assert build_params(a)["rr_inf"] == pytest.approx(0.025 / 0.11878, abs=1e-4)


def test_build_params_rejects_g_above_wacc():
    a = dict(ASSUMPTIONS_V0, g_inf=0.25)
    with pytest.raises(ValueError):
        build_params(a)


def test_build_params_rejects_negative_spread():
    with pytest.raises(ValueError, match="s_inf"):
        build_params(dict(ASSUMPTIONS_V0, s_inf=-0.01))


def test_rr_inf_is_g_over_wacc_plus_spread_by_scenario():
    # G3's D13 v1: ROIC_inf = w_inf + s_inf, spreads 0 / 1.5% / 2.5%, w_inf 6.88%
    expected = {"bear": 0.3635, "base": 0.2984, "growth": 0.2666}
    for name, s in S_INF.items():
        p = build_params(dict(ASSUMPTIONS_V0, s_inf=s))
        assert p["rr_inf"] == pytest.approx(expected[name], abs=1e-4)
