# D19 - FCFF module v1.0, frozen (G2 -> G1, G4)

**Date:** 12/12/2026 - **Authors:** G2 (Jacopo, Antonio) - **Status:** FINAL, `params["status"] == "real"`
**Units:** billions of USD, rates as decimals - **Years:** t = 0 = FY2025 close; t = 1..10 = FY2026..FY2035

The function, the parameter values and the names are those of v0.7 (18/11/2026):
the sigma = 0 flows are identical in every cell. Only the status changes, from
`provisional` to `real`, because the last open point is closed: operating
working capital of 2016 and 2025, checked on the 10-K (D12 v4, section 3).

After the freeze a parameter changes only if a reviewer finds an error, with a
new version number and a notice to all groups.

| File | Content |
|---|---|
| `fcff.py` | `fcff()`, `growth_path()`, `convergence_path()`, `build_params()`, `scenario_assumptions()` and the final parameters |
| `test_fcff.py`, `test_extreme_paths.py` | 46 + 25 automated tests (pytest) |
| `D02_interface_v3.md` | interface contract with G4, unchanged |
| `generate_outputs.py` | writes `outputs/` |
| `outputs/FCFF_deterministic_v1.0_G2.csv` | sigma = 0 flows, 3 scenarios + 5-point spread sensitivity |
| `outputs/paper_values_G2.csv` | the other numbers quoted in sections 2.5 and 2.6 |
| `data/history_2016_2025.csv` | 10-year history behind q, the margins, D&A, capex, NWC and ROIC |
| `check_paper_numbers.py` | checks that every number in the text is in the output or on a cited page |
| `paper/G2_sections_2_5_2_6_FINAL.tex` | sections 2.5 and 2.6, one block to paste in Overleaf |
| `D11_annobase_v3_G2.csv`, `D12_definizioni_v4_G2.md`, `D14_regime_v6_G2.csv` | base year, definitions, maturity values (Italian) |
| `G2_D19_registro_ipotesi_limiti.tex` | assumptions register and limits (Italian) |

## How to run

```bash
pytest -q                          # 71 tests
python generate_outputs.py         # needs numpy; --g3 path/to/D13_wacc_terminal.py for the USD per share rows
python check_paper_numbers.py      # 0 not found, 0 numbers without a source
```

```python
from fcff import ASSUMPTIONS_V0, build_params, fcff, scenario_assumptions

params = build_params(scenario_assumptions("base"))      # "bear", "base", "growth"
assert params["status"] == "real"
nopat, reinvest, flows = fcff(revenues, ASSUMPTIONS_V0["ricavo_base"], params)   # revenues: (N, 10)
```

## Final parameters

Pages are printed pages of the FY2025 10-K (PDF page = printed + 2).

| Parameter | Bear / Base / Growth | Basis |
|---|---|---|
| `ricavo_base` | 93.925 | net revenue FY2025, p. 58 |
| margin 2026 -> 2030 | 15.09% -> 13.95% / 15.37% -> 15.35% / 15.49% -> 15.95% | G1's D10 V3, from the normalized 15.38% |
| `m_inf` | 13.8% / 15.3% / 16.0% | min / median / max of the 2016-25 normalized margin |
| tax | 19% in years 1-5, then to 21% | 1.949 / 10.244, p. 58; statutory rate, p. 79 (H10) |
| `da`, `capex` | 3.5%, 5.5% of revenue | 2016-25 averages (3.54%, 5.53%) |
| `nwc` | -3.1% of the change in revenue | (-3.703 + 2.724) / (93.925 - 62.799) |
| `g_inf`, `w_inf` | 2.5%, 6.878% | G1 and G3 |
| `s_inf` -> `rr_inf` | 0 / 1.5 / 2.5 points -> 0.363 / 0.298 / 0.267 | ROIC_inf = w_inf + s_inf; 5 points only as a sensitivity |
| `k` | 0.5 | course guide, p. 28 |

## Checks for the final run (sigma = 0)

Flows: every cell of `outputs/FCFF_deterministic_v1.0_G2.csv`. The value of year 11 is
`NOPAT_11 = R_10 (1 + g_inf) m_inf (1 - tau_inf)`, not `NOPAT_10 (1 + g_inf)`.
With G3's code (D13 v2, bridge -42.021, 1.366 bn shares) the value per share is
84.5 / 124.0 / 157.4 USD. These are check values: the results of the paper are those of G4's final run.

## Limits

Full list in the register. The main ones: taxes are symmetric; the margin does not react to
revenue shocks; a small step (1/32 of the gap) remains between 2035 and maturity; the 2022-24
receivables from TBG cannot be isolated (historical ROIC only); the current share of poppi's contingent
consideration (0.278 in total) is not disclosed and stays in NWC (at most about 0.1 USD per share).
