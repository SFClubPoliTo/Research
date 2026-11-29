"""Grafici dei risultati gia calcolati dalla pipeline."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


SCENARIOS = ("bear", "base", "growth")
COLORS = {"bear": "#bc4749", "base": "#277da8", "growth": "#39845a"}


def show_pipeline_plots(results, output_dir=None, show=True):
    output_dir = Path(output_dir) if output_dir else Path(__file__).resolve().parents[1] / "output" / "grafici"
    output_dir.mkdir(parents=True, exist_ok=True)
    baseline = results[None]
    reference = baseline["base"]
    data = reference["plot_data"]
    caption = (f"Valutazione {data['valuation_date']} | {reference['n_paths']:,} percorsi per scenario | "
               f"seed {reference['seed']} | stato: {reference['status']}")
    sigma_note = f"Sigma D04: {reference['sigma_used']:.4%}"
    figures = []

    def finish(fig, title, filename, note):
        fig.suptitle(title, fontsize=16, fontweight="bold", y=.98)
        fig.text(.5, .035, caption + "\n" + note, ha="center", va="center", fontsize=9)
        fig.tight_layout(rect=(0, .10, 1, .91))
        for ax in fig.axes:
            ax.spines[["top", "right"]].set_visible(False)
        for extension in ("png", "pdf"):
            fig.savefig(output_dir / f"{filename}.{extension}", dpi=180)
        figures.append(fig)

    # Stessi intervalli e stessi assi: il confronto fra scenari resta leggibile.
    fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharex=True, sharey=True)
    bins = np.histogram_bin_edges(np.concatenate([baseline[s]["prices_array"] for s in SCENARIOS]), bins=65)
    for ax, scenario in zip(axes, SCENARIOS):
        result = baseline[scenario]
        ax.hist(result["prices_array"], bins=bins, weights=np.full(result["n_paths"], 100/result["n_paths"]),
                color=COLORS[scenario], alpha=.8)
        ax.axvline(result["price_median"], color=COLORS[scenario], lw=2, label=f"Mediana {result['price_median']:.2f}")
        ax.axvline(result["price_p5"], color=COLORS[scenario], ls=":", label="P5 / P95")
        ax.axvline(result["price_p95"], color=COLORS[scenario], ls=":")
        ax.axvline(data["reference_price"], color="#333333", ls="--", label=f"Prezzo riferimento {data['reference_price']:.2f}")
        ax.set(title=scenario.capitalize(), xlabel="Valore per azione (USD)")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Percorsi per intervallo (%)")
    finish(fig, "Distribuzione del valore per azione", "01_distribuzioni", sigma_note)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5), sharex=True, sharey=True)
    for ax, scenario in zip(axes, SCENARIOS):
        labels = []
        for row, key in enumerate((.038, None, .093)):
            result = results[key][scenario]
            labels.append(f"Sigma {result['sigma_used']:.4%}")
            ax.hlines(row, result["price_p5"], result["price_p95"], color=COLORS[scenario], lw=5, alpha=.5)
            ax.plot([result["price_p5"], result["price_p95"]], [row, row], "|", color=COLORS[scenario], ms=13)
            ax.plot(result["price_median"], row, "o", color=COLORS[scenario])
        ax.axvline(data["reference_price"], color="#333333", ls="--")
        ax.set(yticks=range(3), yticklabels=labels, ylim=(-.5, 2.5), title=scenario.capitalize(), xlabel="Valore per azione (USD)")
        ax.grid(axis="x", alpha=.2)
    finish(fig, "Sensibilita alla volatilita dei ricavi", "02_sensibilita_sigma",
           "Segmento: P5-P95 | Punto: mediana | Linea tratteggiata: prezzo di riferimento")

    fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharex=True, sharey=True)
    for ax, scenario in zip(axes, SCENARIOS):
        result = baseline[scenario]
        years = result["scenario"]["years"]
        low, median, high = np.percentile(result["revenues_matrix"], [5, 50, 95], axis=0)
        ax.fill_between(years, low, high, color=COLORS[scenario], alpha=.2, label="P5-P95 annuali")
        ax.plot(years, median, color=COLORS[scenario], lw=2, label="Mediana simulata")
        ax.plot(years, result["plot_data"]["expected_revenues"], color="#333333", ls="--", label="Traiettoria attesa D05")
        ax.set(title=scenario.capitalize(), xlabel="Anno fiscale", xticks=years[::2])
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    axes[0].set_ylabel("Ricavi (miliardi USD)")
    finish(fig, "Ricavi attesi e incertezza nel tempo", "03_ricavi", sigma_note + " | Percentili calcolati separatamente per ciascun anno")

    fig, axes = plt.subplots(1, 2, figsize=(16, 7), gridspec_kw={"width_ratios": [1, 1.5]})
    explicit = np.array([baseline[s]["plot_data"]["pv_explicit_mean"] for s in SCENARIOS])
    terminal = np.array([baseline[s]["plot_data"]["pv_tv_mean"] for s in SCENARIOS])
    axes[0].bar(SCENARIOS, explicit, color="#277da8", label="FCFF espliciti attualizzati")
    axes[0].bar(SCENARIOS, terminal, bottom=explicit, color="#a9c8d8", label="Terminal value attualizzato")
    for i, total in enumerate(explicit+terminal):
        axes[0].text(i, total, f"{total:.2f}", ha="center", va="bottom", fontsize=9)
    axes[0].set(title="Composizione dell'enterprise value medio", ylabel="Miliardi USD")
    axes[0].margins(y=.15)
    axes[0].legend(fontsize=8)

    # Le rettifiche del ponte sono costanti, quindi si raccordano anche alle medie.
    items = data["bridge_items"]
    positives = sum(v for v in items.values() if v > 0)
    debt = sum(v for k, v in items.items() if "debt" in k)
    other = sum(items.values()) - positives - debt
    start = reference["ev_mean"]
    levels = [start, start+positives, start+positives+debt, start+positives+debt+other]
    amounts = [start, positives, debt, other, data["equity_mean"]]
    bottoms = [0, min(levels[0:2]), min(levels[1:3]), min(levels[2:4]), 0]
    labels = ["Enterprise\nvalue", "Cassa e altre\nattivita", "Debiti\nfinanziari", "Altre\nrettifiche", "Equity\nvalue"]
    axes[1].bar(range(5), np.abs(amounts), bottom=bottoms,
                color=["#277da8", "#39845a", "#bc4749", "#bc4749", "#277da8"])
    for i, amount in enumerate(amounts):
        axes[1].text(i, bottoms[i]+abs(amount), f"{amount:+.2f}" if i in (1,2,3) else f"{amount:.2f}",
                     ha="center", va="bottom", fontsize=9)
    for i in range(4):
        axes[1].plot([i+.4, i+.6], [levels[i]]*2, color="#777777", lw=1)
    axes[1].set(xticks=range(5), xticklabels=labels, title="Scenario base: ponte EV-equity", ylabel="Miliardi USD")
    axes[1].margins(y=.15)
    finish(fig, "Composizione del valore e ponte verso l'equity", "04_composizione_valore", sigma_note + " | Valori medi sugli stessi percorsi")

    print(f"\nGrafici salvati in: {output_dir.resolve()} (PNG e PDF)")
    if show and plt.get_backend().lower() != "agg":
        print("Le figure si aprono in finestre separate; chiuderle per terminare il programma.")
        plt.show()
    else:
        if show:
            print("Ambiente senza finestre grafiche: aprire i PNG o PDF salvati.")
        for fig in figures:
            plt.close(fig)
    return figures
