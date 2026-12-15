# D02 - Contratto di interfaccia della funzione `fcff` (G2 -> G4)

**Data:** 07/11/2026 - **Versione:** v3.1 (v3 del 04/11; sostituisce la v2 del 28/10) - **Autori:** G2 (Jacopo, Antonio)
**Unità:** miliardi di USD, tassi in decimali - **Anni:** t = 0 = chiusura FY2025; t = 1..10 = FY2026..FY2035

## Cosa fa

Riceve i ricavi già simulati da G4 (un percorso per riga) e restituisce, per ogni
percorso e anno, NOPAT, reinvestimento e FCFF. Non sconta e non calcola il terminal
value (lo fa G3).

## Firma

```python
nopat, reinvest, fcff = fcff(ricavi, ricavo_base, params)
```

## Input

| Nome | Tipo / forma | Unità | Significato |
|---|---|---|---|
| `ricavi` | `np.ndarray (N, 10)` | mld USD | ricavi simulati; riga = percorso, colonna 0 = FY2026, colonna 9 = FY2035 |
| `ricavo_base` | `float` | mld USD | ricavi FY2025 (93.925), letti dal file di configurazione comune |
| `params["margine"]` | `(10,)` | decimale | margine operativo (EBIT / ricavi) per anno, anni 6-10 già convergenti verso `m_inf` con la ricorsiva (k) |
| `params["aliquota"]` | `(10,)` | decimale in [0, 1] | aliquota sul reddito operativo, anni 6-10 già convergenti verso `tau_inf` con la ricorsiva (k) |
| `params["da"]` | `(5,)` | decimale | ammortamenti / ricavi, anni 1-5 |
| `params["capex"]` | `(5,)` | decimale | capex / ricavi, anni 1-5 |
| `params["nwc"]` | `(5,)` | decimale | variazione capitale circolante / variazione ricavi, anni 1-5 (può essere negativo) |
| `params["rr_inf"]` | scalare | decimale | reinvestimento / NOPAT a regime = `g_inf / roic_inf` |
| `params["k"]` | scalare in (0, 1] | - | velocità di convergenza della guida del corso (p. 28), 0.5 |
| `params["status"]` | `str` | - | `"provisional"` oppure `"real"`; ignorato da `fcff`, serve alla pipeline |

Chiavi in più nel dizionario `params` sono ignorate (anche la vecchia `reinv_rate`).

## Output

Tre `np.ndarray` di forma `(N, 10)`, stessa forma di `ricavi`, in **mld USD**:
`nopat`, `reinvest`, `fcff`, con `fcff = nopat - reinvest` cella per cella.

## Formule

```
NOPAT_t = R_t * margine_t * (1 - aliquota_t)                       t = 1..10

Reinv_t = R_t * (capex_t - da_t) + (R_t - R_{t-1}) * nwc_t         t = 1..5   (R_0 = ricavo_base)

rr_5    = Reinv_5 / NOPAT_5                                        per ogni percorso
rr_t    = rr_{t-1} + k * (rr_inf - rr_{t-1})                        t = 6..10
Reinv_t = rr_t * NOPAT_t                                           t = 6..10

FCFF_t  = NOPAT_t - Reinv_t
```

La convergenza degli anni 6-10 (crescita, margine, aliquota, `rr`) segue la formula
ricorsiva della guida del corso (p. 28, appendice del paper su Arm):
`x_t = x_{t-1} + k (x_inf - x_{t-1})`, con k = 0.5, la stessa usata da G1 negli scenari.
Con k = 0.5 all'anno 10 resta 1/32 della distanza iniziale; i valori di maturità
valgono dall'anno 11 nel terminal value di G3,
`TV = NOPAT_11 (1 - g/ROIC) / (WACC - g)` con `NOPAT_11 = R_10 (1 + g) m_inf (1 - tau_inf)`:
un piccolo scalino tra anno 10 e 11, da dichiarare nel registro delle ipotesi.
Capex e circolante **non** vanno sottratti di nuovo nel terminale.

## Percorsi di crescita degli scenari

`growth_path(growth_explicit, g_inf, k=0.5)` restituisce i 10 tassi di crescita di uno
scenario: anni 1-5 come dati da G1, anni 6-10 con la ricorsiva verso `g_inf`
(riproduce i tassi 2031-35 di `PEP_scenari.xlsx`). Con la
decisione del 04/11 (opzione 1) G4 fa un Monte Carlo attorno a **ciascuno** dei tre
scenari (bear / base / growth), usando questi tassi come drift e la stessa sigma per
tutti:

```
log R_t = log R_{t-1} + log(1 + g_t) - sigma^2/2 + sigma * Z_t
```

Il termine `- sigma^2/2` fa coincidere il percorso **medio** con lo scenario; con
sigma = 0 si ritrova esattamente il percorso deterministico.

## Errori

`ValueError` se: `ricavi` non ha forma `(N, 10)`, contiene valori <= 0, NaN o inf;
`ricavo_base` <= 0; aliquota fuori da [0, 1]; parametro mancante (anche `rr_inf` e `k`);
lunghezza diversa da quella attesa; NaN/inf nei parametri; `rr_inf` o `k` non scalari; `k` fuori da (0, 1];
margine dell'anno 5 <= 0 o aliquota dell'anno 5 = 1 (NOPAT_5 deve essere positivo
per calcolare `rr_5`).
**Nessun clipping:** FCFF negativi sono restituiti così come sono.

## Esempio (numeri inventati, solo per provare la pipeline)

`ricavo_base = 100`, margine 0.15, aliquota 0.20, da 0.04, capex 0.05, nwc 0.10,
`rr_inf` 0.10, k 0.5. Due percorsi, primi tre anni:

| Percorso | Anno | Ricavi | NOPAT | Reinvestimento | FCFF |
|---|---|---|---|---|---|
| 1 | 1 | 104 | 12.48 | 1.44 | 11.04 |
| 1 | 2 | 108 | 12.96 | 1.48 | 11.48 |
| 1 | 3 | 112 | 13.44 | 1.52 | 11.92 |
| 2 | 1 | 102 | 12.24 | 1.22 | 11.02 |
| 2 | 2 | 104 | 12.48 | 1.24 | 11.24 |
| 2 | 3 | 106 | 12.72 | 1.26 | 11.46 |

Calcolo della prima riga: NOPAT = 104 x 0.15 x 0.80 = 12.48;
Reinv = 104 x (0.05 - 0.04) + (104 - 100) x 0.10 = 1.04 + 0.40 = 1.44;
FCFF = 12.48 - 1.44 = 11.04.

```python
import numpy as np
from fcff import fcff

ricavi = np.array([[104, 108, 112, 116, 120, 124, 128, 132, 136, 140],
                   [102, 104, 106, 108, 110, 112, 114, 116, 118, 120]], dtype=float)
params = {"margine": [0.15] * 10, "aliquota": [0.20] * 10,
          "da": [0.04] * 5, "capex": [0.05] * 5, "nwc": [0.10] * 5,
          "rr_inf": 0.10, "k": 0.5, "status": "provisional"}

nopat, reinvest, flussi = fcff(ricavi, 100.0, params)
print(flussi[:, :3])   # [[11.04 11.48 11.92] [11.02 11.24 11.46]]
```

## Cosa cambia nella v3.1 (07/11)

- **Convergenza ricorsiva della guida** (k = 0.5) al posto di quella lineare, per
  allinearsi a G1 e G3. Nuova chiave obbligatoria `params["k"]` (già in `PARAMS_V0`).

## Cosa cambia nella v3 rispetto alla v2 del 28/10

- **Opzione B adottata:** `reinv_rate` (vettore fisso calcolato sul percorso
  deterministico) è sostituito da `rr_inf` (scalare). `fcff` calcola `rr_5`
  percorso per percorso, quindi nessun salto all'anno 6 su nessun percorso o
  scenario. Con tre scenari dal drift diverso, l'opzione A avrebbe prodotto il
  salto su tutto il bear e tutto il bull.
- **Nuova funzione `growth_path`** per costruire i percorsi di crescita degli scenari.
- **t = 0 = chiusura FY2025** confermato.
- Il file si chiama ora `D02_interface_v3.md` (sostituisce `D02_interface_v2.md`).

## Richieste a G4

1. **Flag di stato:** il run finale deve fermarsi se `params["status"] != "real"`.
2. **Chiavi `rr_inf` e `k`:** usare `PARAMS_V0` aggiornato (le contiene già); se
   costruite `params` a mano, sostituite `reinv_rate` con `rr_inf` e aggiungete `k`.
3. **Controllo sigma = 0:** nel README di D07 c'è il percorso di riferimento
   (4% negli anni 1-5, poi ricorsiva con k = 0.5 verso 2.5%, da 93.925) con i FCFF attesi; con
   sigma = 0 la pipeline deve riprodurli.
