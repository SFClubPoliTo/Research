"""Grafici dei risultati gia calcolati dalla pipeline."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np


SCENARIOS = ("bear", "base", "growth")
COLORS = {"bear": "#bc4749", "base": "#277da8", "growth": "#39845a"}


def show_pipeline_plots(results, output_dir=None, show=True):
    output_dir = Path(output_dir) if output_dir else Path(__file__).resolve().parents[1] / "output" / "grafici"
    output_dir.mkdir(parents=True, exist_ok=True)
    baseline = results[None]
    reference = baseline["base"]
    data = reference["plot_data"]
    caption = (f"Valuation {data['valuation_date']} | {reference['n_paths']:,} paths per scenario | "
               f"seed {reference['seed']} | status: {dict(provvisory='provisional').get(reference['status'], reference['status'])}")
    sigma_note = f"Sigma D04: {reference['sigma_used']:.4%}"
    figures = []
    sections = []
    descriptions = {
        "01_distribuzioni": "Each panel shows the simulated value per share for one scenario using the historically estimated revenue volatility. Bar heights are percentages of paths in each bin. The solid line marks the median, dotted lines mark the 5th and 95th percentiles, and the dashed line shows the reference share price. Shared axes and bins allow direct comparison across scenarios. These distributions reflect uncertainty under the model assumptions, not guaranteed future market prices.",
        "02_sensibilita_sigma": "Each scenario is evaluated at three revenue volatility levels: 3.8%, the D04 historical estimate, and 9.3%. Dots show median values per share; horizontal intervals span the 5th to 95th percentiles. The dashed line marks the reference share price. Wider intervals indicate greater valuation uncertainty. The scenarios retain their own assumptions while volatility changes; the same random seed is used across runs.",
        "03_ricavi": "The black line shows corrected historical revenue from D04, the same series used to estimate volatility. Forecasts begin in 2026 and connect to the last historical observation. For each scenario, the coloured line is the simulated median, the shaded fan spans the annual 5th to 95th percentiles, and the dashed line shows the D05 expected trajectory. The band is calculated separately for each year: it is not a single simulated path or a guarantee that a whole path stays inside it. Revenue is expressed in billions of US dollars.",
        "04_composizione_valore": "Each bar divides mean enterprise value into discounted forecast cash flows and discounted terminal value. The total above each bar is expressed in billions of US dollars.",
        "04b_equity_bridge": "Starting from mean enterprise value in the base scenario, the bridge adds cash and other assets and deducts financial debt and other adjustments to arrive at mean equity value. All amounts are in billions of US dollars.",
        "06_revenue_paths": "All paths start at the observed 2025 revenue. Thin lines show individual simulations through 2035. The three outlined lines show annual mean revenue within each scenario. Darker regions contain more overlapping paths. No scenario probabilities are assumed.",
        "07_percentiles": "P5, P50 and P95 are the 5th, 50th and 95th percentiles of simulated value per share. The last row gives the share of paths strictly above the reference price, calculated before rounding.",
        "05_overlaid_distributions": "The bear, base and growth value-per-share distributions are overlaid using identical bins and the historical D04 volatility estimate. Each scenario is normalised separately, so bar heights represent the percentage of that scenario's simulated paths in each bin. Overlapping areas show where scenario outcomes coincide; the dashed line marks the reference share price. The scenarios are compared, not combined: this chart assigns no probabilities to the scenarios and does not represent a blended valuation.",
    }

    def finish(fig, title, filename, note):
        fig.suptitle(title, fontsize=18, fontweight="bold", y=.98)
        fig.text(.5, .035, caption + "\n" + note, ha="center", va="center", fontsize=11)
        fig.tight_layout(rect=(0, .10, 1, .91))
        for ax in fig.axes:
            ax.spines[["top", "right"]].set_visible(False)
        for extension in ("png", "pdf"):
            fig.savefig(output_dir / f"{filename}.{extension}", dpi=180)
        figures.append(fig)
        sections.append(f"## {title}\n\n{descriptions[filename]}")

    # Stessi intervalli e stessi assi: il confronto fra scenari resta leggibile.
    fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharex=True, sharey=True)
    bins = np.histogram_bin_edges(np.concatenate([baseline[s]["prices_array"] for s in SCENARIOS]), bins=65)
    for ax, scenario in zip(axes, SCENARIOS):
        result = baseline[scenario]
        ax.hist(result["prices_array"], bins=bins, weights=np.full(result["n_paths"], 100/result["n_paths"]),
                color=COLORS[scenario], alpha=.8)
        ax.axvline(result["price_median"], color=COLORS[scenario], lw=2, label=f"Median {result['price_median']:.2f}")
        ax.axvline(result["price_p5"], color=COLORS[scenario], ls=":", label="P5 / P95")
        ax.axvline(result["price_p95"], color=COLORS[scenario], ls=":")
        ax.axvline(data["reference_price"], color="#333333", ls="--", label=f"Reference price {data['reference_price']:.2f}")
        ax.set(title=scenario.capitalize(), xlabel="Value per share (USD)")
        ax.legend(fontsize=10)
    axes[0].set_ylabel("Paths per bin (%)")
    finish(fig, "Value per share distributions", "01_distribuzioni", sigma_note)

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
        ax.set(yticks=range(3), yticklabels=labels, ylim=(-.5, 2.5), title=scenario.capitalize(), xlabel="Value per share (USD)")
        ax.grid(axis="x", alpha=.2)
    finish(fig, "Sensitivity to revenue volatility", "02_sensibilita_sigma",
           "Interval: P5-P95 | Dot: median | Dashed line: reference price")

    history = reference["sigma_calibration"]
    history_path = Path(__file__).resolve().parents[1] / history["source"]
    with history_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    historical_years = np.array([int(row["Anno"]) for row in rows])
    historical_revenues = np.array([float(row[history["column"]]) for row in rows])

    fig, axes = plt.subplots(1, 3, figsize=(15, 6), sharex=True, sharey=True)
    for ax, scenario in zip(axes, SCENARIOS):
        result = baseline[scenario]
        years = result["scenario"]["years"]
        low, median, high = np.percentile(result["revenues_matrix"], [5, 50, 95], axis=0)
        years = np.r_[historical_years[-1], years]
        low, median, high = [np.r_[historical_revenues[-1], values] for values in (low, median, high)]
        ax.plot(historical_years, historical_revenues, color="#222222", lw=2, label="D04 historical revenue")
        ax.axvline((historical_years[-1] + years[1]) / 2, color="#999999", ls=":", lw=1)
        ax.fill_between(years, low, high, color=COLORS[scenario], alpha=.2, label="Annual P5-P95")
        ax.plot(years, median, color=COLORS[scenario], lw=2, label="Simulated median")
        ax.plot(years, np.r_[historical_revenues[-1], result["plot_data"]["expected_revenues"]], color="#333333", ls="--", label="D05 expected trajectory")
        ax.set(title=scenario.capitalize(), xlabel="Fiscal year", xticks=np.arange(historical_years[0], years[-1]+1, 3))
        ax.legend(fontsize=10)
        ax.grid(alpha=.2)
    axes[0].set_ylabel("Revenue (USD billion)")
    finish(fig, "Historical revenue and forecast uncertainty", "03_ricavi", sigma_note + " | Percentiles calculated separately for each year")

    fig, ax = plt.subplots(figsize=(10, 6))
    explicit = np.array([baseline[s]["plot_data"]["pv_explicit_mean"] for s in SCENARIOS])
    terminal = np.array([baseline[s]["plot_data"]["pv_tv_mean"] for s in SCENARIOS])
    ax.bar(SCENARIOS, explicit, color="#277da8", label="PV of forecast FCFF")
    ax.bar(SCENARIOS, terminal, bottom=explicit, color="#a9c8d8", label="PV of terminal value")
    for i, total in enumerate(explicit+terminal):
        ax.text(i, total, f"{total:.2f}", ha="center", va="bottom", fontsize=9)
    ax.set(ylabel="USD billion")
    ax.margins(y=.15)
    ax.legend(fontsize=8)

    finish(fig, "Mean enterprise value composition", "04_composizione_valore", sigma_note)

    fig, ax = plt.subplots(figsize=(11, 6))
    # Le rettifiche del ponte sono costanti, quindi si raccordano anche alle medie.
    items = data["bridge_items"]
    positives = sum(v for v in items.values() if v > 0)
    debt = sum(v for k, v in items.items() if "debt" in k)
    other = sum(items.values()) - positives - debt
    start = reference["ev_mean"]
    levels = [start, start+positives, start+positives+debt, start+positives+debt+other]
    amounts = [start, positives, debt, other, data["equity_mean"]]
    bottoms = [0, min(levels[0:2]), min(levels[1:3]), min(levels[2:4]), 0]
    labels = ["Enterprise\nvalue", "Cash and other\nassets", "Financial\ndebt", "Other\nadjustments", "Equity\nvalue"]
    ax.bar(range(5), np.abs(amounts), bottom=bottoms,
                color=["#277da8", "#39845a", "#bc4749", "#bc4749", "#277da8"])
    for i, amount in enumerate(amounts):
        ax.text(i, bottoms[i]+abs(amount), f"{amount:+.2f}" if i in (1,2,3) else f"{amount:.2f}",
                     ha="center", va="bottom", fontsize=9)
    for i in range(4):
        ax.plot([i+.4, i+.6], [levels[i]]*2, color="#777777", lw=1)
    ax.set(xticks=range(5), xticklabels=labels, ylabel="USD billion")
    ax.margins(y=.15)
    finish(fig, "Base scenario: EV-to-equity bridge", "04b_equity_bridge", sigma_note + " | Mean values across the same simulated paths")

    fig, ax = plt.subplots(figsize=(15, 6))
    for scenario in SCENARIOS:
        values = baseline[scenario]["prices_array"]
        ax.hist(values, bins=bins, weights=np.full(len(values), 100 / len(values)),
                color=COLORS[scenario], alpha=.35, label=scenario.capitalize())
    ax.axvline(data["reference_price"], color="#333333", ls="--",
               label=f"Reference price {data['reference_price']:.2f}")
    ax.set(xlabel="Value per share (USD)", ylabel="Paths per bin (%)")
    ax.legend()
    finish(fig, "Scenario comparison: overlaid value distributions", "05_overlaid_distributions", sigma_note)

    fig, ax = plt.subplots(figsize=(12, 6.5))
    years = np.r_[historical_years[-1], reference["scenario"]["years"]]
    paths = np.stack([baseline[name]["revenues_matrix"] for name in SCENARIOS], axis=1)
    paths = np.pad(paths, ((0, 0), (0, 0), (1, 0)), constant_values=historical_revenues[-1])
    # Alterniamo gli scenari per non coprire i primi con gli ultimi.
    values = paths.reshape(-1, len(years))
    lines = np.stack((np.broadcast_to(years, values.shape), values), axis=-1)
    ax.add_collection(LineCollection(lines, colors=[COLORS[s] for s in SCENARIOS],
                                     linewidths=.38, alpha=.035, rasterized=True))
    for name, mean in zip(SCENARIOS, paths.mean(axis=0)):
        ax.plot(years, mean, color="white", lw=4)
        ax.plot(years, mean, color=COLORS[name], lw=2.3, label=f"{name.capitalize()} mean")
    ax.set(xticks=years, xlim=(years[0], years[-1]), xlabel="Fiscal year", ylabel="Revenue (USD billion)")
    ax.legend(loc="upper left")
    ax.grid(alpha=.15)
    finish(fig, "Monte Carlo revenue paths", "06_revenue_paths", sigma_note + " | All paths shown")

    prices = np.stack([baseline[s]["prices_array"] for s in SCENARIOS])
    threshold = data["reference_price"]
    rows = [[label, *(f"{v:.2f}" for v in row)] for label, row in
            zip(("P5", "P50", "P95"), np.percentile(prices, [5, 50, 95], axis=1))]
    rows.append([f"Probability of value above {threshold:.2f}",
                 *(f"{v:.2%}" for v in (prices > threshold).mean(axis=1))])
    headings = ["", *(s.capitalize() for s in SCENARIOS)]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.axis("off")
    table = ax.table(cellText=rows, colLabels=headings, colWidths=[.52, .16, .16, .16],
                     cellLoc="right", colLoc="right", bbox=[.02, .08, .96, .9])
    table.auto_set_font_size(False)
    table.set_fontsize(13)
    for (i, j), cell in table.get_celld().items():
        cell.visible_edges = "TB" if i == 0 else "B" if i == len(rows) else ""
        if j == 0:
            cell.get_text().set_ha("left")
    finish(fig, "Percentiles of value per share (USD)", "07_percentiles", sigma_note)

    latex = [r"\begin{table}[htbp]", r"\centering", r"\caption{Percentiles of value per share (USD).}",
             r"\begin{tabular}{lrrr}", r"\hline", " & ".join(headings) + r" \\", r"\hline"]
    latex.extend(" & ".join(row).replace("%", r"\%") + r" \\" for row in rows)
    latex.extend([r"\hline", r"\end{tabular}", r"\end{table}"])
    (output_dir / "07_percentiles.tex").write_text("\n".join(latex) + "\n", encoding="utf-8")

    (output_dir / "chart_descriptions.md").write_text(
        "# Chart descriptions\n\n" + "\n\n".join(sections) + "\n", encoding="utf-8")

    print(f"\nCharts saved to: {output_dir.resolve()} (PNG and PDF)")
    if show and plt.get_backend().lower() != "agg":
        print("Charts open in separate windows; close them to finish the program.")
        plt.show()
    else:
        if show:
            print("No graphical display: open the saved PNG or PDF files.")
        for fig in figures:
            plt.close(fig)
    return figures
