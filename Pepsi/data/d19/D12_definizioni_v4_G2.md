# D12 — Definizioni di margine operativo e ROIC (G2 → G5, G1, G3)
**Versione:** v4, 12/12/2026 (chiude la v3 del 18/11; nessun numero cambia)  
**Stato:** DEFINITIVO. NWC 2016 e 2025 confermato da Antonio il 12/12 e ricontrollato sul 10-K FY2025; crediti TBG 2022–24 passati tra i limiti (sez. 3 e 6). Pensioni confermate da G3 il 02/12  
**Unità:** USD miliardi; margini e aliquote in quota decimale  
**Fonti:** 10-K PepsiCo FY2016–FY2025 (SEC; pagine stampate, pagina PDF = stampata + 2), registro `PepsiCo_NWC.xlsx`, D12 peer v2 di G5 (18/11), D10 V3 e PEP_scenari di G1

## 0. Cosa cambia
**Dalla v3 alla v4 (12/12):**
- NWC chiuso: TCJA 0,965 e pensioni correnti 0,130 stanno nelle altre passività correnti del 2025 (sez. 3). Driver −3,1% definitivo.
- Crediti TBG 2022–24: non isolabili dai 10-K, passano tra i limiti. Toccano solo il ROIC storico.
- Nuovo limite: corrispettivo potenziale per poppi (0,278), effetto di circa 0,1 USD per azione (sez. 6).
- Correzione: il funded status delle pensioni è a p. 87 del 10-K, non p. 86.
- Codice: fcff v1.0 (stessi numeri della v0.7).

**Dalla v2 alla v3 (18/11):**

| Punto | v2 | v3 |
|---|---|---|
| q | "oneri di ristrutturazione / ricavi" | Solo la parte **dentro l'utile operativo**; quella nelle pensioni, sotto l'EBIT, è esclusa. G5 ha adottato la stessa regola per tutti i peer, e ora anche a loro q viene 0,497% (sez. 1) |
| Oneri di acquisizione e cessione | Non trattati | **Restano fuori dal margine**, perché la crescita di G1 è solo organica. Il caso normalizzato diventa una sensibilità (sez. 1.2) |
| Margini di scenario | Non indicati | D10 V3 di G1, che parte dal 15,38% (sez. 1.3) |
| Driver NWC | "Solo diagnostico" | −3,1% incrementale 2016→2025, usato nel codice fcff v0.7 (sez. 3) |
| ROIC di regime | D14 v4 | D14 v5, più la sensibilità con spread al 5% suggerita da G5 (sez. 4) |
| Peer | Richiesta | Parere di G5 ricevuto (sez. 5.1) |
| Limiti | — | Aggiunto il profilo temporale del piano di produttività rispetto a q (sez. 6) |

## 1. Margine operativo normalizzato
`EBIT_norm,t = core operating profit_t − q × ricavi_t`

`core operating profit_t = EBIT GAAP_t + rettifiche della riconciliazione ufficiale_t` (10-K, "Items Affecting Comparability")

`m_t = EBIT_norm,t / ricavi netti GAAP_t`

`q = media aritmetica 2016–2025 di (oneri di ristrutturazione dentro l'utile operativo / ricavi)`

**FY2025, riconciliazione (p. 47, mln USD):**

| Voce | Importo |
|---|---:|
| EBIT GAAP (p. 58) | 11.498 |
| Mark-to-market sulle materie prime | (1) |
| Ristrutturazioni (piano di produttività 2019) | 964 |
| Oneri di acquisizione e cessione | 453 |
| Svalutazioni e altri oneri | 1.946 |
| Imposte indirette e sul reddito | 82 |
| Pensioni | (30) |
| **Core operating profit** | **14.912** |

Altri 19 mln di ristrutturazioni sono registrati nella voce pensioni, sotto l'utile operativo: non sono nell'EBIT, quindi non entrano né nel core né in q.

**Calcolo:** q = 0,497% → costo normale 0,467 → EBIT normalizzato 14,445; ricavi 93,925 → **margine normalizzato 15,38%**.

q = 0,497% è un'**ipotesi G2**, non un dato GAAP. Ogni peer ha la propria q, calcolata con la stessa regola. Non vanno riaggiunte due volte voci già incluse nel core.

### 1.1 Perché le ristrutturazioni si normalizzano
Il piano di produttività 2019 è stato esteso al 2030 (p. 48): costo totale previsto 6,15 mld, 3,6 già sostenuti, circa 0,9 nel 2026. Sono costi che continueranno anche negli anni di previsione, quindi non si escludono: al posto del valore effettivo si mette un costo medio pari a q × ricavi.

### 1.2 Oneri di acquisizione e cessione (453 mln nel 2025)
**Decisione G2: esclusi dal margine.** Il margine resta 15,38%.

**Perché.** Il criterio è lo stesso delle ristrutturazioni: un costo resta nel margine se l'attività che lo genera è nei flussi proiettati.
- La crescita dei ricavi di G1 è **solo organica**. In PEP_scenari le acquisizioni nette sono a 0 ("non applicata") e anche le righe "Cambio + M&A" sono a 0 in tutti gli scenari.
- Nel D10 V3 i 453 mln sono dentro le rettifiche per segmento (Ipotesi, righe 23–29, totale 3.414): G1 li riaggiunge e dal margine toglie solo q.
- Se nei flussi non ci sono acquisizioni, non ci sono nemmeno i loro costi. Le ristrutturazioni invece fanno parte di un piano già annunciato fino al 2030.

**Storico (mld USD):**

| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0,075 | 0,055 | 0,255 | −0,004 | 0,074 | 0,041 | 0,022 | 0,453 |

Sono presenti 7 anni su 10; la media è lo 0,119% dei ricavi.

**Sensibilità** (valore per azione, scenario base, senza simulazione, codice di G3):

| Trattamento | Margine 2025 | USD per azione |
|---|---:|---:|
| **A. Esclusi (scelta G2)** | **15,38%** | **124,0** |
| B. Normalizzati come q (0,119% dei ricavi) | 15,26% | circa 122,7 |
| C. Lasciati nel margine (regola di G5 per i peer) | 14,90% | circa 118,9 |

B e C sono approssimati: spostano il margine di tutti gli anni, compreso m_inf, della stessa quantità. Se G1 aggiungesse M&A agli scenari, il caso corretto diventerebbe B.

**Differenza con G5.** G5 non toglie questi oneri ai peer, perché compaiono solo nelle riconciliazioni "core" o "adjusted" di alcune aziende: toglierli solo a chi li pubblica renderebbe i margini non confrontabili. Le due regole hanno scopi diversi: G5 confronta aziende, il DCF proietta i flussi di PepsiCo. Per il confronto con i peer si usa il margine di G5, con la regola di G5.

### 1.3 Margini di scenario (D10 V3 di G1)
Gli anni 1–5 vanno in modo lineare dal 15,38% al margine 2030; gli anni 6–10 convergono a m_inf con k = 0,5.

| Scenario | 2030 | m_inf |
|---|---:|---:|
| Bear | 13,95% | 13,8% |
| Base | 15,35% | 15,3% |
| Growth | 15,95% | 16,0% |

m_inf corrisponde a minimo, mediana e massimo del margine normalizzato 2016–25 di G2. Nel codice fcff v1.0 si ritrovano le celle 2031 e 2035 del D10 V3 con uno scarto massimo di 1e-12.

## 2. NOPAT e fiscalità
`NOPAT_t = EBIT_norm,t × (1 − τ_t)`

- **Confronti preliminari:** il 21% è una convenzione G2 pro forma, non l'aliquota legale di ogni società internazionale. Dove possibile si affianca il ROIC con l'aliquota normale del peer.
- **PepsiCo:** l'aliquota effettiva FY2025 è il 19,03% (1,949 / 10,244, p. 58).
- **DCF:** τ = 19% negli anni 1–5, poi converge al 21%. Il 21% è anche l'aliquota del terminal value e del WACC di G3.

## 3. Capitale circolante operativo
**Perimetro (D11 v3):**  
`NWC = Accounts and notes receivable, net + rimanenze + altre attività correnti operative − fornitori − accrued marketplace spending − accrued compensation and benefits − altre passività correnti operative`

**Esclusi:**
- cassa e titoli;
- debiti finanziari;
- dividendi da pagare;
- lease liabilities correnti;
- corrispettivi di acquisizione (SodaStream 2018–19);
- TCJA;
- pensioni correnti;
- attività e passività held for sale (succhi, 2021).

**Note sulla serie:**
- I crediti sono il totale "Accounts and notes receivable, net", che comprende anche altri crediti.
- Per il 2016 le altre attività correnti sono il comparativo riclassificato del 2017 (0,908).
- TCJA 2018–19: la parte corrente è stimata con i pagamenti riportati nei rendiconti degli anni successivi (registro di Antonio). È una stima, non un saldo di bilancio.
- **TBG:** i crediti 2022–24 non si possono isolare dai 10-K (c'è il fondo svalutazione, non il saldo netto): nessuna rettifica, è un limite dichiarato. Nel 2025 i crediti TBG residui sono classificati tra i non correnti.

**Driver del codice:** `nwc = ΔNWC / Δricavi = (−3,703 + 2,724) / (93,925 − 62,799) = −3,1%` (2016→2025). Il reinvestimento in circolante è Δricavi × nwc, quindi serve il rapporto incrementale. Il livello medio NWC/ricavi 2016–25 (−4,95%) resta solo come riferimento storico. Usarlo come driver cambia il valore di circa +0,2 USD per azione.

Il −3,1% usa solo il 2016 e il 2025, e i due anni sono puliti (verifica di Antonio, 12/12, ricontrollata sul 10-K FY2025):
- **Pensioni correnti 2025:** 61 + 14 + 55 = 130 mln, voce "other current liabilities" della nota 7 (p. 87).
- **TCJA 2025:** 965 mln da pagare nel 2026 (pp. 50 e 80), quindi corrente. Il 10-K non lo mostra in una riga separata: la collocazione tra le altre passività correnti (5,771, p. 107) è dedotta dalla scadenza.
- **TBG 2025:** crediti tra le attività non correnti (p. 107, nota (a)), quindi già fuori.
- **2016:** precede sia il TCJA sia TBG; tolte solo le pensioni correnti (0,097).

`NWC 2025 = −4,798 + 0,965 + 0,130 = −3,703`; `NWC 2016 = −2,821 + 0,097 = −2,724`.

## 4. Capitale investito e ROIC
`IC_t = PP&E netto_t + NWC_t (+ goodwill_t + intangibili_t)`

`ROIC_t = NOPAT_t / [(IC_t−1 + IC_t) / 2]`

Il ROIC si calcola in due versioni, con e senza goodwill e immateriali. Gli asset ROU restano fuori da IC. Le partecipazioni valutate a parte non entrano nel capitale operativo.

**FY2025:**
- IC medio 2024–25: 58,04 con goodwill e immateriali, 24,88 senza;
- NOPAT pro forma 11,41;
- ROIC **19,7%** e **45,9%**; il NWC 2024 può comprendere crediti TBG non isolabili (limite 6);
- G5 trova 20,6% con goodwill sugli ultimi 12 mesi a settembre 2026: i due valori sono coerenti.

**ROIC di regime** (D14 v6, deciso con G3): `ROIC_inf = WACC di regime + spread`, con WACC di regime 6,88% (G3, all'8/10/2026) e spread 0 / 1,5 / 2,5% (D21 di G1). Con g = 2,5%:

| Scenario | ROIC_inf | g / ROIC_inf | USD per azione |
|---|---:|---:|---:|
| Bear | 6,88% | 36,3% | 84,5 |
| Base | 8,38% | 29,8% | 124,0 |
| Growth | 9,38% | 26,7% | 157,4 |
| Sensibilità: spread 5% (G5) | 11,88% | 21,0% | 105,0 / 138,9 / 168,7 |

Valori di controllo senza simulazione, flussi fcff v1.0, codice di G3, prezzo di confronto 128,34. I valori ufficiali del paper sono quelli del run finale di G4. Lo spread al 5% è una sensibilità, non un quarto scenario. G5 la propone perché il ROIC attuale di PepsiCo (20,6%) è vicino a quello dei marchi forti (KO, MNST, HSY: 19–43%), mentre la mediana dei peer Tier 1 è 8,4%.

## 5. Leasing, pensioni, partecipazioni e peer
- **Leasing:** il costo operativo resta nei flussi; lease liability fuori dal debito del ponte; attività ROU fuori da IC. L'ammortamento ROU di 0,727 del 2025 è separato dai 3,451 di D&A. Per i peer IFRS 16 serve una riconciliazione documentata, altrimenti il confronto va fatto a parte.
- **Pensioni:** nell'EBIT resta solo il costo del servizio; le altre componenti sono sotto l'utile operativo, quindi nessuna rettifica. Nel ponte di G3 i deficit USA e assistenza medica al netto delle imposte: (0,233 + 0,468) × (1 − 0,21) = 0,554 (p. 87). Il surplus delle pensioni internazionali (0,725) non si conta. Confermato da G3 il 02/12.
- **Compensi in azioni:** costo operativo, non si riaggiungono.
- **TBG e joint venture:** i crediti TBG sono fuori dal NWC e valgono zero nel ponte (G3, 12/11). Se una partecipazione è valutata a parte, i suoi utili non devono restare anche nell'EBIT proiettato.
- **Immateriali acquistati:** l'ammortamento resta nell'EBIT.
- **Perimetro:** ricavi, EBIT e capitale investito coerenti nel tempo. Prima del 2022 c'è il business succhi, poi ceduto.

### 5.1 Parere di G5 (D12 peer v2, 18/11)
- **q:** uguale alla nostra (0,497%), con la regola "solo la parte dentro l'utile operativo" applicata a tutti i peer.
- **Margine:** mediana Tier 1 15,7%. PepsiCo 15,6% sugli ultimi 12 mesi con la regola di G5 (14,90% sul 2025). Lo scarto con il nostro 15,38% sono interamente i 453 mln (sez. 1.2).
- **ROIC con avviamento:** mediana Tier 1 8,4%, PepsiCo 20,6%. Lo spread di regime di 1,5% nello scenario base è quindi prudente rispetto alla storia di PepsiCo, ma vicino ai peer. G5 userà lo spread al 5% nel confronto con la valutazione relativa (D17).

## 6. Limiti e condizioni di chiusura
**Limiti dichiarati:**
1. **Profilo temporale delle ristrutturazioni.** q × ricavi vale circa 0,48 mld nel 2026, contro circa 0,9 mld previsti da PepsiCo (p. 48), con la maggior parte del piano entro il 2027. Sul totale 2026–30 i due importi quasi coincidono: q × ricavi nello scenario base fa 2,59 mld, il residuo del piano è 2,55 mld (6,15 − 3,6). q quindi non sottostima il costo complessivo, ma lo distribuisce in modo uniforme: i costi dei primi anni sono un po' sottostimati, quelli degli anni successivi sovrastimati.
2. **q dopo il 2030.** Il piano finisce nel 2030; tenere q anche nella maturità presuppone che PepsiCo continui con piani simili, come ha fatto negli ultimi 10 anni.
3. **Oneri di acquisizione:** la scelta dipende dalla crescita solo organica di G1 (sez. 1.2).
4. **Crediti:** sono il totale "Accounts and notes receivable, net", non i soli crediti commerciali.
5. **TCJA 2018–19:** la parte corrente è stimata; vale solo per la serie storica, non per il driver.

6. **TBG 2022–24:** i crediti non sono isolabili e restano nel NWC di quegli anni. Riguarda il ROIC storico e il livello medio NWC/ricavi (−4,95%), non il driver.
7. **Poppi:** il corrispettivo potenziale per l'acquisizione (0,278 a fine 2025, p. 98) non è una voce operativa: con la regola già usata per SodaStream andrebbe escluso. Il 10-K collega a poppi l'aumento delle altre passività correnti (p. 107, nota (d)), ma non dice quanto del corrispettivo sia corrente: i traguardi scadono entro il terzo trimestre 2027. Non è stato tolto. Se fosse tutto corrente, il driver passerebbe da −3,1% a −2,3% e il valore base scenderebbe di circa 0,1 USD per azione.

**Condizioni di chiusura della v3, tutte chiuse:**
- (i) crediti TBG 2022–24: messi tra i limiti (limite 6);
- (ii) NWC 2016 e 2025 pulito da TCJA e TBG: confermato il 12/12 (sez. 3);
- (iii) pensioni: confermate da G3 il 02/12 (sez. 5);
- (iv) peer: parere di G5 ricevuto (sez. 5.1).

**Fonti per i controlli:**
- FY2019: SP p. 76, nota p. 120;
- FY2021: SP p. 63, nota p. 106 e held for sale;
- FY2024: SP p. 65, nota p. 113, imposte p. 84, nota TBG; riconciliazione p. 50;
- FY2025: SP p. 62, nota p. 107, riconciliazione p. 47, piano di produttività p. 48;
- pagine anno per anno nel foglio `PAGINE_FONTI`.
