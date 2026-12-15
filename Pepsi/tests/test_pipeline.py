from pathlib import Path
import numpy as np
import pytest
import yaml
from src.pipeline import run_pipeline
from src.revenues.scenarios import prepare_scenario
from src.fcff.assumptions import scenario_assumptions
from src.fcff.model import build_params, fcff
from src.rates.model import compute_enterprise_value


def test_d05_pipeline_matches_deterministic_valuation():
    root = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((root / "config/config.yaml").read_text())
    cfg, info = prepare_scenario(cfg)
    a = scenario_assumptions(info['scenario'])
    r = cfg['revenues']['r0'] * np.cumprod(1 + np.array(info['g_path']))
    _, _, flows = fcff(r[None,:], cfg['revenues']['r0'], build_params(a))
    # NOPAT_11 = R_10 (1 + g) m_inf (1 - tau_inf), eq. (2.4): calcolato da G3, non passato
    rates = dict(cfg['rates_and_terminal'], margin_terminal=a['m_inf'])
    ev = compute_enterprise_value(r[None,:], flows, rates, w_inf=a['w_inf'], s_inf=a['s_inf'])
    nopat_11 = r[-1] * (1 + rates['g_terminal']) * a['m_inf'] * (1 - rates['tax_terminal'])
    tv = nopat_11 * (1 - a['g_inf'] / (a['w_inf'] + a['s_inf'])) / (a['w_inf'] - a['g_inf'])
    assert ev['pv_tv'][0] == pytest.approx(tv * ev['df_vector'][-1], rel=1e-12)
    expected = (ev['ev'][0] + sum(cfg['bridge']['items'].values())) / cfg['bridge']['diluted_shares']
    result = run_pipeline(override_sigma=0)
    np.testing.assert_allclose(result['prices_array'], expected)
    assert result['sigma_calibration']['sigma'] == pytest.approx(.05294302584051538)


def test_final_run_blocks_provisional_data():
    with pytest.raises(RuntimeError):
        run_pipeline(is_final_run=True)


@pytest.mark.parametrize('sigma', [-1, float('nan')])
def test_invalid_sigma(sigma):
    with pytest.raises(ValueError):
        run_pipeline(override_sigma=sigma)
