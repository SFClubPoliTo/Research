"""Controllo sigma = 0 contro i valori di riferimento G2 (D19 v1.0, D18 v1).

- data/d19/outputs/FCFF_deterministic_v1.0_G2.csv: flussi deterministici per scenario
  (crescita G_SCENARIO + growth_path, margini D10 V3, spread S_INF / 5 punti);
- data/d18/values_paper_G2.csv: EV, TV_H, peso TV e prezzo del paper, calcolati
  con NOPAT_11 = R_10 (1 + g) m_inf (1 - tau_inf), eq. (2.4).
"""
import csv
from pathlib import Path

import numpy as np
import pytest
import yaml

from src.fcff.assumptions import G_SCENARIO, S_INF_SENSITIVITY, scenario_assumptions
from src.fcff.model import build_params, fcff, growth_path
from src.pipeline import run_pipeline
from src.rates.model import compute_enterprise_value

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "config/config.yaml").read_text(encoding="utf-8"))
CASES = {"bear": ("bear", None), "base": ("base", None), "growth": ("growth", None),
         "bear_spread5": ("bear", S_INF_SENSITIVITY),
         "base_spread5": ("base", S_INF_SENSITIVITY),
         "growth_spread5": ("growth", S_INF_SENSITIVITY)}


def deterministic(name, s_inf=None):
    a = scenario_assumptions(name, s_inf)
    R = a["ricavo_base"] * np.cumprod(1 + growth_path([G_SCENARIO[name]] * 5, a["g_inf"]))
    return a, R[None, :], fcff(R[None, :], a["ricavo_base"], build_params(a))


def price_from_ev(ev):
    return (ev + sum(CFG["bridge"]["items"].values())) / CFG["bridge"]["diluted_shares"]


def test_deterministic_flows_match_g2_csv():
    with open(ROOT / "data/d19/outputs/FCFF_deterministic_v1.0_G2.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert {r["scenario"] for r in rows} == set(CASES)
    for label, (name, s_inf) in CASES.items():
        ref = [r for r in rows if r["scenario"] == label]
        _, R, (nopat, reinv, flow) = deterministic(name, s_inf)
        for col, got in [("ricavi_USD_mld", R), ("NOPAT_USD_mld", nopat),
                         ("reinvestimento_USD_mld", reinv), ("FCFF_USD_mld", flow)]:
            np.testing.assert_allclose(got[0], [float(r[col]) for r in ref],
                                       rtol=0, atol=5e-5, err_msg=f"{label} {col}")


@pytest.mark.parametrize("name", ["bear", "base", "growth"])
def test_valuation_matches_values_paper(name):
    with open(ROOT / "data/d18/values_paper_G2.csv", encoding="utf-8-sig") as f:
        paper = {r["macro"]: float(r["value"]) for r in csv.DictReader(f)}
    a, R, (_, _, flow) = deterministic(name)
    rates = dict(CFG["rates_and_terminal"], margin_terminal=a["m_inf"])
    ev = compute_enterprise_value(R, flow, rates, w_inf=a["w_inf"], s_inf=a["s_inf"])
    key = name.capitalize()
    assert ev["ev"][0] == pytest.approx(paper[f"gpEv{key}"], rel=1e-12)
    assert ev["pv_tv"][0] / ev["df_vector"][-1] == pytest.approx(paper[f"gpTvH{key}"], rel=1e-12)
    assert ev["tv_weight"][0] == pytest.approx(paper[f"gpTvWeight{key}"], rel=1e-12)
    assert price_from_ev(ev["ev"][0]) == pytest.approx(paper[f"gpPrice{key}"], rel=1e-12)
    if name == "base":
        a, R, (_, _, flow) = deterministic(name, S_INF_SENSITIVITY)
        ev = compute_enterprise_value(R, flow, rates, w_inf=a["w_inf"], s_inf=a["s_inf"])
        assert price_from_ev(ev["ev"][0]) == pytest.approx(paper["gpPriceSpreadBase"], rel=1e-12)


@pytest.mark.parametrize("name, expected", [("bear", 84.52), ("base", 123.96), ("growth", 157.37)])
def test_pipeline_sigma_zero_on_d05(name, expected):
    """Pipeline con i ricavi D05 e sigma = 0: valori della prova G2 (= codice G3)."""
    res = run_pipeline(override_sigma=0, scenario=name)
    np.testing.assert_allclose(res["prices_array"], res["prices_array"][0], rtol=0, atol=1e-9)
    assert res["price_mean"] == pytest.approx(expected, abs=0.005)
