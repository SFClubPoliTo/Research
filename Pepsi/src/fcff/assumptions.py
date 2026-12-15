"""Ipotesi G2 (D19 v1.0) per scenario, lette da config/config.yaml.

Il config è l'unica fonte dei valori: questo modulo li espone con i nomi del
fcff.py di G2 (ASSUMPTIONS_V0, M_SCENARIO, S_INF, ...), così i test D07/D18 di
G2 girano sul repo senza costanti duplicate nel codice.
"""
from pathlib import Path

import yaml

from src.fcff.model import build_params

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "config.yaml"
# chiavi di fcff_parameters che dipendono dallo scenario
SCENARIO_KEYS = ("m_growth", "m_inf", "s_inf")


def load_config(path=CONFIG_PATH):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def scenario_assumptions(name, s_inf=None, cfg=None):
    """Ipotesi di uno scenario: margini D10 e spread S_INF dello scenario,
    salvo s_inf esplicito (es. S_INF_SENSITIVITY). cfg = config completo,
    di default config/config.yaml."""
    cfg = CONFIG if cfg is None else cfg
    p = cfg["fcff_parameters"]
    if name not in p["s_inf"]:
        raise ValueError(f"unknown scenario: {name}")
    a = {k: v for k, v in p.items() if k not in SCENARIO_KEYS + ("s_sensitivity",)}
    a.update(ricavo_base=float(cfg["revenues"]["r0"]),
             m_growth=list(p["m_growth"][name]),
             m_inf=float(p["m_inf"][name]),
             s_inf=float(p["s_inf"][name] if s_inf is None else s_inf))
    return a


CONFIG = load_config()
_P = CONFIG["fcff_parameters"]

M_SCENARIO = {n: {"m_growth": list(_P["m_growth"][n]), "m_inf": float(_P["m_inf"][n])}
              for n in _P["s_inf"]}
S_INF = {n: float(s) for n, s in _P["s_inf"].items()}
S_INF_SENSITIVITY = float(_P["s_sensitivity"])
G_SCENARIO = {n: float(g) for n, g in CONFIG["revenues"]["d05"]["g_explicit_g2"].items()}
ASSUMPTIONS_V0 = scenario_assumptions("base")
PARAMS_V0 = build_params(ASSUMPTIONS_V0)
