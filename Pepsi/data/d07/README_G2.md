# D07 - fcff v0.7 (G2 -> G4)

**Date:** 18/11/2026 (v0 of 28/10, v0.2 of 04/11, v0.3 of 07/11, v0.4 of 10/11, v0.5 of 11/11, v0.6 of 12/11) - **Authors:** G2 (Jacopo, Antonio) - **Status:** PROVISIONAL
**Units:** billions of USD, rates as decimals - **Years:** t = 0 = FY2025 close; t = 1..10 = FY2026..FY2035 (valuation date 8 Oct 2026, see below)

## What this is

The FCFF function that the G4 pipeline calls on every simulated revenue path,
running on provisional, labelled parameters. The base-year values are in
`D11_annobase_v2_G2.csv` (10/11); margins by scenario come from G1's D10 V3
(14/11). The parameters stay provisional until the NWC perimeter is checked
and the spreads are confirmed.

| File | Content |
|---|---|
| `fcff.py` | `fcff()`, `growth_path()`, `convergence_path()`, `build_params()`, `scenario_assumptions()`, `ASSUMPTIONS_V0`, `PARAMS_V0`, `M_SCENARIO`, `G_SCENARIO`, `S_INF`, `S_INF_SENSITIVITY` |
| `genera_fcff_deterministico.py` | writes `../FCFF_deterministico_v0.7_G2.csv` (sigma = 0 flows, 3 scenarios + spread sensitivity) |
| `test_fcff.py` | unit tests (pytest) |
| `D02_interface_v3.md` | interface contract v3 (option B, `rr_inf`, `k`); replaces `D02_interface_v2.md` |

## What changed

**v0.7 (18/11)** - margins by scenario from G1 (D10 V3), spread sensitivity from G5
- **Margins by scenario** (`M_SCENARIO`): G1's D10 V3 now starts from our
  normalised FY2025 margin (15.38%) and goes linearly to the 2030 target, then
  converges with k = 0.5 to the maturity margin: bear 13.95% -> 13.8%,
  base 15.35% -> 15.3%, growth 15.95% -> 16.0%. Years 6-10 of G1's file use the
  same recursion as `build_params`; checked to 1e-12 on the 2031 and 2035 cells.
  `ASSUMPTIONS_V0` = base scenario (`m_inf` 0.153, was 0.1533 from D14).
- **One call per scenario:** `build_params(scenario_assumptions("bear"))`
  sets margins and spread together (growth rates in `G_SCENARIO`).
- **`S_INF_SENSITIVITY` = 0.05** (ROIC_inf 11.88%): sensitivity suggested by G5
  (peer note of 13/11), not a fourth scenario.
- `fcff()` and the `params` keys do not change. Reference output recomputed.
- With G3's code (D13 v2, bridge -42.021, 1.366 bn shares), sigma = 0:
  value per share bear 84.5 / base 124.0 / growth 157.4 USD; with a 5-point
  spread 105.0 / 139.0 / 168.7 (price 128.34). Provisional, plumbing check only.

**v0.6 (12/11)** - valuation date 8 October 2026, new WACC from G3
- `w_inf` = 6.878% (was 6.67%): risk-free rate and price taken at 8 Oct 2026.
  ROIC_inf = 6.88% / 8.38% / 9.38% and `rr_inf` = 0.363 / 0.298 / 0.267 for
  bear / base / growth. Reference output recomputed (years 6-10 only).
- Valuation-date rule rewritten (flows from 5 Sep, discounting from 8 Oct).

**v0.5 (11/11)** - maturity ROIC as in G3's terminal value (D13 v1)
- **`ROIC_inf = w_inf + s_inf`**: maturity WACC plus a spread by scenario
  (`S_INF`: bear 0, base 1.5%, growth 2.5%), replacing the fixed 20% of the
  provisional D14. With `w_inf` = 6.67%: ROIC_inf 6.67% / 8.17% / 9.17% and
  `rr_inf = g_inf / ROIC_inf` = 0.375 / 0.306 / 0.273 (was 0.125).
- `ASSUMPTIONS_V0` has `w_inf` and `s_inf` instead of `roic_inf`;
  `build_params` rejects `s_inf < 0` and `g_inf >= w_inf`. The `fcff` function
  and the `params` keys do not change. One `params` per scenario:
  `build_params(dict(ASSUMPTIONS_V0, s_inf=S_INF["bear"]))`.
- Flows and terminal value now use the same reinvestment rate, so there is no
  jump at year 11. Side effect: reinvestment roughly doubles over years 6-10
  (rr from 0.151 to 0.301 in the reference path), so FCFF dips in years 6-8.

**v0.4 (10/11)** - no change to the function or the interface, only to the provisional values
- **Margin, years 1-5: 0.1538** (was 0.159). Restructuring rule decided in G2:
  core operating profit minus the 10-year average of restructuring / revenue
  (0.497%), i.e. 14.912 - 0.467 = 14.445 on 93.925 (`D11_annobase_v2_G2.csv`).
- **`m_inf`: 0.1533** (was 0.155): central case of the provisional D14
  (10-year median of the normalised margin). `roic_inf` stays 0.20 (cases 0.18 / 0.22).
- G1's D10 v1 is **not** plugged in yet: its path starts from the GAAP margin
  (12.24%), not from the normalised one; rebasing asked to G1 on 10/11.
- Page numbers corrected: printed page = PDF page - 2 (the earlier "+ 3" made
  every citation one page too low). The reference output below is recomputed.

**v0.3 (07/11)**
- **Convergence = Arm recursion of the course guide** (`Guida_Valuation_PEP.pdf`,
  p. 28): `x_t = x_{t-1} + k (x_inf - x_{t-1})`, k = 0.5, for growth, margin,
  tax and reinvestment rate in years 6-10. Replaces the linear convergence
  of v0.2, so G2 uses the same rule as G1's scenarios (`PEP_scenari.xlsx`) and G3.
- **New required key `params["k"]`** (scalar in (0, 1]); `PARAMS_V0` has k = 0.5.
- `linear_path` is replaced by `convergence_path(x_start, x_inf, k)`.

**v0.2 (04/11)**
- **Option B:** `params["reinv_rate"]` (vector) replaced by `params["rr_inf"]`
  (scalar = `g_inf / roic_inf`); `rr_5 = Reinv_5 / NOPAT_5` on each path, so
  no jump at year 6. A params dict with only `reinv_rate` raises `ValueError`.
- **`growth_path(growth_explicit, g_inf, k)`:** the 10 growth rates of a scenario.
- Parameters from Antonio's data: `nwc` -0.031 (10-year pooled), `tau_inf` 0.21.

## Valuation date (decided with G3, 12/11)

The valuation date is **8 October 2026**: the Q3 10-Q (balance sheet of
5 September 2026) was released that day before the market opened, so value
and price use the same information. Comparison price: close of 8 October,
128.34 USD. `fcff` does not change: it still returns the full FY2026..FY2035
flows, with FY2025 revenue as the base. G3 applies the rule when discounting:

- flows are counted from the balance-sheet date: of FY2026 only the 112 days
  from 5 Sep to the year end of 26 Dec 2026 count, on a fiscal year of 364
  days, `FCFF_2026 x 112/364` (30.8%); the first 252 days are already in the
  cash and debt of the 10-Q;
- discounting starts on the valuation date: 79/364 = 0.22 years for FY2026,
  then 1.22, 2.22, ..., 9.22 for FY2035 and for the terminal value, i.e.
  `DF_1 = (1 + w_1)^(-79/364)` and `DF_t = DF_{t-1} / (1 + w_t)`;
- WACC at 8 Oct 2026 (risk-free 5.22%, G3 D13 v2): 6.752% in years 1-5, 6.878% at maturity;
- bridge (G3 D13 v2): -42.021, i.e. 10-Q of 5 Sep 2026 minus dividends
  payable (2.036); no TCJA liability (paid before 5 Sep), no euro notes of
  16 October 2026, TBG receivables at zero;
- the simulation is unchanged: the base year is FY2025 and FY2026 revenue is
  a full-year forecast with full-year volatility, as in the course guide;
- the sigma = 0 check must use the same rule on both sides. Checked on 12/11:
  G2's deterministic flows fed into G3's `D13_wacc_terminal.py` (terminal value
  at 21% tax) give the same EV as G2's own discounting, to the last digit.

## Usage

```python
import numpy as np
from fcff import fcff, growth_path, PARAMS_V0, ASSUMPTIONS_V0

base = ASSUMPTIONS_V0["ricavo_base"]
nopat, reinvest, flows = fcff(ricavi, base, PARAMS_V0)
# ricavi: np.ndarray (N, 10), column 0 = FY2026
# outputs: np.ndarray (N, 10), bn USD
```

### Scenarios + Monte Carlo (option 1, decided 04/11)

Three scenarios (bear / base / growth, from G1) differ in growth for years 1-5
and all converge toward the same `g_inf`. A Monte Carlo runs around **each**
scenario, using its growth path as drift and the same sigma for all three:
three price distributions.

```python
N, sigma = 10_000, 0.0529                                # sigma from G4 (11/11)
g = growth_path([0.0345] * 5, ASSUMPTIONS_V0["g_inf"])  # G1 base scenario, 10 rates
z = np.random.default_rng(0).standard_normal((N, 10))
log_steps = np.log1p(g) - sigma**2 / 2 + sigma * z      # sigma common to all scenarios
ricavi = base * np.exp(np.cumsum(log_steps, axis=1))     # (N, 10)
```

The `- sigma**2 / 2` term makes the **mean** path equal the scenario path
(without it the mean is higher by `exp(sigma**2 t / 2)`). With sigma = 0 the
pipeline must reproduce the deterministic scenario exactly (reference below).
`growth_path` reproduces G1's 2031-35 rates and revenue 2035 (base: 127.0).

Sigma measures only the noise around each scenario: the structural
differences are already in the scenarios, so a sigma that includes the 2015
and 2021-22 shocks counts them twice (see G1's D04 v2: 5.29% full sample,
3.85% without 2020-22).

Requires Python 3.9+ and numpy; tests need pytest. Run the tests from this
folder:

```bash
pytest -q
```

## Model

- Growth, t = 1..5: `NOPAT = R m (1 - tau)`, `Reinv = R (capex - da) + (R_t - R_{t-1}) nwc`
- Transition, t = 6..10: growth, margin, tax and `rr_t = Reinv_t / NOPAT_t`
  follow `x_t = x_{t-1} + k (x_inf - x_{t-1})`, k = 0.5; `rr` starts from the
  path's own `rr_5` and moves toward `rr_inf = g_inf / roic_inf`;
  `Reinv = rr_t NOPAT`
- `FCFF = NOPAT - Reinv`. No clipping: negative FCFF is returned as is.
- With k = 0.5, year 10 keeps (1 - k)^5 = 1/32 of the initial gap (e.g. tax
  20.94% instead of 21%, rr 0.2938 instead of 0.298). The maturity values
  apply from year 11 in G3's terminal value
  `TV = NOPAT_11 (1 - g/ROIC) / (WACC - g)`, with
  `NOPAT_11 = R_10 (1 + g_inf) m_inf (1 - tau_inf)`: a small, declared step
  between year 10 and 11, as in G1's scenarios (2036+ = g*).
  G3 must not subtract capex or NWC again.

## Provisional parameters

All values are PROVISIONAL except `ricavo_base`. Pages are printed pages of the
FY2025 10-K (PDF page = printed + 2). "Antonio" = `G2 Pepsi aggiornato 2016-2025.xlsx`; D11 / D14 = `D11_annobase_v2_G2.csv`, `D14_provvisorio_v5_G2.csv`.

| Parameter | Value | Basis | Replaced by |
|---|---|---|---|
| `ricavo_base` | 93.925 | Net revenue FY2025, p. 58 (real) | - |
| margin, years 1-5 | base 0.15373 -> 0.15349 | G1's D10 V3 (`M_SCENARIO`), starting from the normalised FY2025 margin 15.38% (D11: core 14.912, p. 47, minus 0.497% of revenue). Bear to 13.95%, growth to 15.95% in 2030 | D10 final |
| `m_inf` | 0.153 | G1's D10 V3, base (bear 0.138, growth 0.16): median / min / max of the normalised margin 2016-25 | D10 final |
| tax, years 1-5 | 0.19 | 1.949 / 10.244, p. 58 (bridge to 21% statutory p. 79) | - |
| `tau_inf` | 0.21 | US statutory, same as G3's WACC (to confirm) | H10 with G3 |
| `da` | 0.035 | D&A / revenue, FY2016-25 average (3.54%); excludes ROU amortisation (0.727 in 2025, already in EBIT as lease cost, p. 60) | D11 |
| `capex` | 0.055 | Capex / revenue, FY2016-25 average (5.53%), gross of PP&E sales | D11 |
| `nwc` | -0.031 | 10-year pooled ratio: (NWC 2025 - NWC 2016) / (R 2025 - R 2016) = (-3.703 + 2.724) / 31.126, operating NWC ex TCJA and pension current liabilities, Antonio | D11 |
| `g_inf` | 0.025 | G1's g* = 2.5%, confirmed by G3 (07/11) | - |
| `w_inf` | 0.0687845 | Maturity WACC at 8 Oct 2026: `wacc_maturity` in G3's `D13_config_v2_G3.yaml`, unrounded (0.068784544747418769), status definitivo | - |
| `s_inf` | 0.015 | ROIC spread over `w_inf`, base scenario (bear 0, growth 0.025), G3 D13 v1 from G1's D21; ROIC_inf = 8.38%. For reference: ROIC with goodwill FY2025 19.7% (G2), LTM Sep 2026 20.5%, Tier 1 peer median 8.4% (G5). Sensitivity 0.05 (`S_INF_SENSITIVITY`) | D14 final |
| `k` | 0.5 | convergence rate, course guide p. 28 (Arm paper, appendix B) | - |

`nwc` is the ratio of sums over the history (G2 guide, Step 3): the
year-by-year ΔNWC/ΔR in Antonio's file is noise (range -1.36 to +1.83, 2025
alone is positive). The sums telescope, so only the two end years matter:
2016 (before the TCJA) and 2025 (TCJA excluded) are on the same definition,
and the gaps in the TCJA column for 2017-21 do not affect it. Still to do:
the same ratio from the cash-flow working-capital lines (excludes FX and
acquired working capital), as a check.

`PARAMS_V0["status"] == "provisional"`: the final run must stop if the status is
not `"real"`.

## Reference output (sigma = 0 check)

Deterministic path: 4% growth for years 1-5, then the recursion with k = 0.5
toward `g_inf` = 2.5% (`growth_path([0.04] * 5, 0.025)`), from 93.925, with
`PARAMS_V0` (base margins of D10 V3). G4's pipeline with sigma = 0 and this revenue path must reproduce
these FCFF values.

| t | FY | Growth | Revenue | NOPAT | Reinvestment | FCFF |
|---|---|---|---|---|---|---|
| 1 | 2026 | 4.00% | 97.682 | 12.164 | 1.837 | 10.327 |
| 2 | 2027 | 4.00% | 101.589 | 12.645 | 1.911 | 10.735 |
| 3 | 2028 | 4.00% | 105.653 | 13.146 | 1.987 | 11.159 |
| 4 | 2029 | 4.00% | 109.879 | 13.666 | 2.067 | 11.600 |
| 5 | 2030 | 4.00% | 114.274 | 14.207 | 2.149 | 12.058 |
| 6 | 2031 | 3.25% | 117.988 | 14.465 | 3.252 | 11.213 |
| 7 | 2032 | 2.88% | 121.380 | 14.776 | 3.865 | 10.910 |
| 8 | 2033 | 2.69% | 124.642 | 15.119 | 4.233 | 10.886 |
| 9 | 2034 | 2.59% | 127.875 | 15.484 | 4.478 | 11.006 |
| 10 | 2035 | 2.55% | 131.132 | 15.864 | 4.661 | 11.203 |

Reinvestment / NOPAT goes from 0.1513 (year 5) to 0.2938 (year 10); 0.298 =
0.025 / 0.0838 from year 11 (base scenario spread).

## Known limits

- Year 10 is 1/32 of the gap away from maturity (k = 0.5, course guide):
  small step into the terminal value, declared in the assumptions register.
- Taxes are symmetric: a negative EBIT produces a tax credit. Extreme-path only
  for PepsiCo; to be decided for v1.
- NWC series 2016-24 not yet homogeneous (TCJA current portion missing in
  2017-19 and 2021): affects ROIC, not the pooled `nwc`.
- Perimeter: all ratios use 10-K reported revenue and EBIT (option (a) of
  the guide); FY2025 is the same on both perimeters.
- Lease, pension, TBG and JV treatment (D03) to be signed with G3. v0.3 assumes
  leases in the flows (lease cost in EBIT, no lease debt in the bridge).
- These numbers are not results on PepsiCo: they only test the plumbing.
