# Pepsi

This project estimates PepsiCo's value per share using a discounted cash flow (DCF) model. It simulates revenue under Bear, Base and Growth scenarios, projects free cash flow to the firm and converts enterprise value into equity value.

The input data are in `data/`, model assumptions in `config/config.yaml` and Python modules in `src/`.

## Run

From the repository root, run these commands with Python 3.

```bash
cd Pepsi
python -m pip install -r requirements.txt
python -m src.pipeline
```

The pipeline prints valuation and sensitivity results, then displays the charts. It saves PNG and PDF figures, chart descriptions and a LaTeX percentile table in `output/grafici/`.

To run the tests from `Pepsi/`, use `python -m pytest tests -q`.
