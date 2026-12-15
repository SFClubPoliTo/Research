"""Extreme-path tests for fcff v0.7 (D18, week 5 of the G2 plan).

They test src/fcff/model.py (fcff() of G2's fcff.py v0.7) on the parameters
of config/config.yaml (src/fcff/assumptions.py), without changing them.
Run from the repo root:  python -m pytest tests/test_fcff_percorsi_estremi.py -q

What they cover:
- Monte Carlo paths at sigma up to 9.3% (upper end of the 95% interval of
  G1's D04 v2), 100,000 paths per scenario: finite outputs, FCFF = NOPAT -
  reinvestment, no negative FCFF with PepsiCo's parameters, rr_5 in a
  narrow range;
- negative FCFF and negative reinvestment are returned as they are (no
  clipping);
- symmetric taxes: a negative EBIT gives a tax credit R * |m| * tau
  (declared limit, no loss carry-forward);
- each path is computed on its own, and the function is homogeneous of
  degree 1 in revenues (no hidden constants in USD).
"""

import numpy as np
import pytest

from src.fcff.assumptions import (ASSUMPTIONS_V0, G_SCENARIO, S_INF,
                                  scenario_assumptions)
from src.fcff.model import build_params, fcff, growth_path

R0 = ASSUMPTIONS_V0["ricavo_base"]
SIGMAS = [0.0, 0.0385, 0.0529, 0.093]   # 0; D04 v2 without 2020-22; full sample; upper 95% bound
N_PATHS = 100_000


def simulate(name, sigma, n=N_PATHS, seed=7):
    """Revenue paths as in the D07 README: log-normal around the scenario."""
    a = scenario_assumptions(name)
    g = growth_path([G_SCENARIO[name]] * 5, a["g_inf"])
    z = np.random.default_rng(seed).standard_normal((n, 10))
    steps = np.log1p(g) - sigma**2 / 2 + sigma * z
    return a, build_params(a), R0 * np.exp(np.cumsum(steps, axis=1))


@pytest.mark.parametrize("name", list(S_INF))
@pytest.mark.parametrize("sigma", SIGMAS)
def test_monte_carlo_outputs_are_finite_and_consistent(name, sigma):
    _, p, R = simulate(name, sigma)
    nopat, reinv, flow = fcff(R, R0, p)
    for out in (nopat, reinv, flow):
        assert out.shape == R.shape
        assert np.all(np.isfinite(out))
    np.testing.assert_allclose(flow, nopat - reinv, atol=1e-12)
    # With PepsiCo's parameters the margin stays positive, so NOPAT > 0
    assert np.all(nopat > 0)


@pytest.mark.parametrize("name", list(S_INF))
def test_no_negative_fcff_even_at_upper_sigma(name):
    """Documented in D18: with the v0.7 parameters no simulated FCFF is
    negative, even at sigma = 9.3%. If a future parameter set produces
    negative FCFF, the function must still return them (see below)."""
    _, p, R = simulate(name, 0.093)
    _, _, flow = fcff(R, R0, p)
    assert flow.min() > 0


@pytest.mark.parametrize("name", list(S_INF))
def test_rr5_stays_in_a_narrow_range_at_upper_sigma(name):
    """rr_5 = Reinv_5 / NOPAT_5 starts the transition of each path. It
    depends on the path only through R_4 / R_5, so a year-5 shock moves it;
    at sigma = 9.3% it stays between 0.05 and 0.32 (deterministic base:
    0.151)."""
    _, p, R = simulate(name, 0.093)
    nopat, reinv, _ = fcff(R, R0, p)
    rr5 = reinv[:, 4] / nopat[:, 4]
    assert 0.05 < rr5.min() and rr5.max() < 0.32


def test_rr5_closed_form_on_a_year5_crash():
    """rr_5 = (capex - da + nwc (1 - R_4 / R_5)) / (m_5 (1 - tau_5)):
    a 50% fall in year 5 with negative NWC raises the reinvestment rate
    (a shrinking business pays down its suppliers)."""
    p = build_params(scenario_assumptions("base"))
    R = R0 * np.cumprod(np.full(10, 1.03))
    R[4:] = R[4:] * 0.5
    nopat, reinv, _ = fcff(R[None, :], R0, p)
    expected = ((p["capex"][4] - p["da"][4] + p["nwc"][4] * (1 - R[3] / R[4]))
                / (p["margine"][4] * (1 - p["aliquota"][4])))
    assert reinv[0, 4] / nopat[0, 4] == pytest.approx(expected, rel=1e-12)
    assert expected > 0.151


def test_negative_fcff_with_losses_is_not_clipped():
    """Losses in years 1-4 (margin -5%) on PepsiCo's other parameters:
    NOPAT and FCFF are negative and are returned as they are."""
    a = scenario_assumptions("base")
    a["m_growth"] = [-0.05] * 4 + [0.05]
    p = build_params(a)
    R = R0 * np.cumprod(np.full((1, 10), 1.02), axis=1)
    nopat, reinv, flow = fcff(R, R0, p)
    assert np.all(nopat[0, :4] < 0) and np.all(flow[0, :4] < 0)
    np.testing.assert_allclose(flow, nopat - reinv, atol=1e-12)


def test_symmetric_tax_gives_a_credit_on_negative_ebit():
    """Declared limit: NOPAT = R m (1 - tau) also when m < 0, i.e. a tax
    credit R |m| tau in the same year (no loss carry-forward)."""
    a = scenario_assumptions("base")
    a["m_growth"] = [-0.05] * 4 + [0.05]
    p = build_params(a)
    R = R0 * np.cumprod(np.full((1, 10), 1.02), axis=1)
    nopat, _, _ = fcff(R, R0, p)
    ebit = R[0, :4] * p["margine"][:4]
    credit = -ebit * p["aliquota"][:4]
    np.testing.assert_allclose(nopat[0, :4], ebit + credit, atol=1e-12)
    assert np.all(credit > 0)


def test_negative_reinvestment_is_not_clipped():
    """With capex = D&A and negative NWC, growth releases cash: reinvestment
    is negative, FCFF > NOPAT, and rr converges from below zero to rr_inf."""
    a = scenario_assumptions("base")
    a["capex"] = a["da"]
    p = build_params(a)
    R = R0 * np.cumprod(np.full((1, 10), 1.10), axis=1)
    nopat, reinv, flow = fcff(R, R0, p)
    assert np.all(reinv[0, :5] < 0) and np.all(flow[0, :5] > nopat[0, :5])
    rr = reinv[0] / nopat[0]
    assert rr[4] < 0 < p["rr_inf"]
    assert np.all(np.diff(rr[4:]) > 0)   # monotone toward rr_inf


def test_each_path_is_computed_on_its_own():
    _, p, R = simulate("base", 0.093, n=200)
    full = fcff(R, R0, p)
    for i in (0, 57, 199):
        alone = fcff(R[i:i + 1], R0, p)
        for a, b in zip(full, alone):
            np.testing.assert_allclose(a[i], b[0], rtol=0, atol=1e-12)


@pytest.mark.parametrize("scale", [1e-6, 1e6])
def test_homogeneous_of_degree_one_in_revenues(scale):
    _, p, R = simulate("growth", 0.093, n=500)
    base = fcff(R, R0, p)
    scaled = fcff(R * scale, R0 * scale, p)
    for a, b in zip(base, scaled):
        np.testing.assert_allclose(b, a * scale, rtol=1e-12)
