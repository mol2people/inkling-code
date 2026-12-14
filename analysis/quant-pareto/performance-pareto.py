"""Performance vs size (Pareto front) and a quantization-adjusted estimate.

Figure 1 (performance-pareto.png): published benchmark scores vs total
parameters, Inkling family (colored) vs open-weights comparisons (grey),
Pareto front as a black step line. Closed-weights models are excluded.
Three panels because no single benchmark covers all four family models
and the two AA Index versions are explicitly NOT comparable:

  AA Index v5.0   -> Inkling 2 Mini (20.1), Inkling 2 Small (30.6)
  AA Index v4.1   -> Inkling-Small (40.0), Inkling (41.0)  [older version]
  DeepSWE v1.1    -> Inkling 2 Mini (48.2), Inkling 2 Small (72.1)

Figure 2 (quant-capability-estimate.png): first-order capability proxy for
each quant = published full-precision score x top-1 token agreement
(vs the lossless reference). HEURISTIC, not a measurement: per-quant
benchmark scores are unpublished for this family, the true score-vs-KLD
mapping is unknown, and agentic coding ability may degrade nonlinearly.
Treat the curves as an indicative envelope, the rank order as tentative.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL, PURPLE, GREY = "#2056a9", "#bd510f", "#007567", "#6b4fa0", "#9aa5ad"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": "#192f40", "axes.axisbelow": True})

FAMILY = {"Inkling 2 Mini": BLUE, "Inkling 2 Small": TEAL,
          "Inkling-Small": "#8a4a00", "Inkling": ORANGE}
PANELS = [("aa_v5", "AA Index (v5.0)"), ("aa_v4", "AA Index (v4.1) · older version, not comparable"),
          ("deepswe", "DeepSWE v1.1 (% resolved)")]

# published full-precision AA Index used for the quant proxy in figure 2
AA = {"Inkling 2 Mini": 20.1, "Inkling 2 Small": 30.6, "Inkling": 41.0}
# locally served quants borrow the stock IQ3_XXS retention (nearest size)
LOCAL_EST = [(10.98, 20.1 * 0.947, "NanoPlus ×2 · est. 19.0"),
             (11.71, 20.1 * 0.947, "pi-adapted UD-IQ3_XXS · est. 19.0")]


def pareto(points):
    """Front of (min params, max score)."""
    front, best = [], float("-inf")
    for p, s in sorted(points):
        if s > best:
            front.append((p, s))
            best = s
    return front


def load():
    with (ROOT / "family-performance.csv").open() as f:
        return [(r["model"], float(r["params_b"]), r["metric"], float(r["value"]))
                for r in csv.DictReader(f)]


def fig_pareto(rows):
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9), layout="constrained")
    for ax, (metric, title) in zip(axes, PANELS):
        pts = [(p, v, m) for m, p, met, v in rows if met == metric]
        grey = [(p, v) for p, v, m in pts if m not in FAMILY]
        fam = [(p, v, m) for p, v, m in pts if m in FAMILY]
        ax.scatter(*zip(*grey), s=22, color=GREY, label="open-weights comparisons", zorder=2)
        front = pareto(sorted([(p, v) for p, v, _ in pts]))
        ax.step(*zip(*front), where="post", color="#192f40", lw=1.2, ls="--",
                alpha=0.6, label="Pareto front", zorder=1)
        for p, v, m in fam:
            ax.scatter([p], [v], s=55, color=FAMILY[m], zorder=3)
            off = (-10, 7) if m == "Inkling 2 Small" else (0, 8)
            ha = "right" if m == "Inkling 2 Small" else "center"
            ax.annotate(m, (p, v), xytext=off, textcoords="offset points",
                        fontsize=8, ha=ha, color=FAMILY[m], fontweight="bold")
        ax.set_xscale("log")
        ax.set(xlabel="Total parameters (B)", title=title, xlim=(20, 3400))
        ax.grid(True, which="both", color="#e2e8ec", lw=0.6)
        ax.tick_params(length=0, pad=6)
    axes[0].legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.savefig(ROOT / "performance-pareto.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


def fig_quant(rows):
    with (ROOT / "quant-pareto.csv").open() as f:
        q = [(r["model"], float(r["gb"]), float(r["top1_pct"]))
             for r in csv.DictReader(f) if r["top1_pct"] and r["source"] != "eaddario"]
    fig, ax = plt.subplots(figsize=(8.2, 4.2), layout="constrained")
    for model, color, ver in [("Inkling 2 Mini", BLUE, "v5.0"), ("Inkling 2 Small", TEAL, "v5.0"),
                              ("Inkling", ORANGE, "v4.1 · older index")]:
        pts = sorted((gb, AA[model] * t / 100) for m, gb, t in q if m == model)
        ax.plot(*zip(*pts), "o-", color=color, lw=1.8, ms=4.5,
                label=f"{model} · full-precision AA {AA[model]} ({ver})")
        ax.annotate(f"{pts[-1][1]:.1f}", pts[-1], xytext=(6, -2),
                    textcoords="offset points", fontsize=8, color=color)
    for gb, est, label in LOCAL_EST:
        ax.scatter([gb], [est], marker="D", s=55, color=PURPLE, zorder=4)
    ax.annotate("this Mac's quants\n(est. from stock IQ3_XXS retention 94.7%)",
                (12.3, 23.2), fontsize=8, color=PURPLE, va="top")
    ax.set_xscale("log")
    ax.set(xlabel="GGUF size (GB)", ylabel="Estimated AA Index (score × top-1 agreement)",
           title="Quantization-adjusted capability · first-order estimate, not measured",
           xlim=(7.5, 1100), ylim=(15, 43))
    ax.axvspan(8, 17.6, color="#e4f3ed", zorder=0)
    ax.annotate("fits on this Mac (24 GB)", (8.3, 15.5), fontsize=8.5, color="#007567")
    ax.grid(True, which="both", color="#e2e8ec", lw=0.6)
    ax.tick_params(length=0, pad=6)
    ax.legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.savefig(ROOT / "quant-capability-estimate.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


def main():
    rows = load()
    fig_pareto(rows)
    fig_quant(rows)


if __name__ == "__main__":
    main()
