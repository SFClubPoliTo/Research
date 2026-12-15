# Moduli della pipeline PepsiCo

Eseguire dalla cartella `Pepsi` con `python -m ...`, per risolvere gli import `src`.

- `revenues/model.py`: `estimate_sigma`, `simulate_revenues` (convenzioni del playground).
- `fcff/model.py`: solo funzioni; `fcff(ricavi, ricavo_base, params)` è identica a quella del `fcff.py`
  di G2 (D19 v1.0, opzione B) e restituisce la tupla `nopat, reinvest, flussi`.
- `fcff/assumptions.py`: ipotesi per scenario lette da `config/config.yaml` (unica fonte), esposte con
  i nomi di G2 (`scenario_assumptions`, `ASSUMPTIONS_V0`, `M_SCENARIO`, `G_SCENARIO`, `S_INF`, ...).
  Documentazione G2 in `data/d19/README.md` e `data/d19/D02_interface_v3.md`.
- `rates/model.py`: `compute_enterprise_value`, attualizzazione e collegamenti alle funzioni G3.
- `bridge/model.py`: `compute_equity_and_price`, collegamento al ponte G3.
- `relative/model.py`: riservato a G5, non chiamato dalla pipeline.
- `pipeline.py`: `run_pipeline(config_path="config/config.yaml", is_final_run=False,
  override_sigma=None, g3_functions=None)`.
