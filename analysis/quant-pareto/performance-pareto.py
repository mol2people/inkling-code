"""Performance vs size (Pareto fronts) and a quantization-adjusted estimate.

Figure 1 (performance-pareto.png) and figure 1b (performance-pareto-2.png):
published benchmark scores vs total parameters. Inkling family colored,
open-weights comparisons grey, Pareto front as a black step line. Closed
big-lab models (OpenAI / Google / Anthropic) have published scores on these
benchmarks but NO published parameter counts, so they are drawn as named
horizontal reference lines and are EXCLUDED from the Pareto front.

Panels (no single benchmark covers all four Inklings; AA v4.1 and v5.0 are
explicitly not comparable):
  aa_v5              AA Index v5.0        Mini 20.1, Small 30.6, and gen-1
                                          Inkling-Small 12.9 / Inkling 13.0
                                          (AA-published, xhigh effort)
  aa_v4              AA Index v4.1        gen-1 only (older version)
  deepswe            DeepSWE v1.1         Mini 48.2, Small 72.1
  swebench_verified  SWE-bench Verified   Mini 79.2, Small 82.2, Inkling 77.6
                     (bash-only, lab cards)
  swebench_pro_hard  SWE-bench Pro v2     Mini 77.9, Small 86.3,
                     Hard                 Inkling-Small 56.5
  gpqa               GPQA Diamond         Mini 86.6, Small 93.0,
                                          Inkling-Small 89.5, Inkling 87.2
  hle                HLE text-only        Small 44.1, Inkling 29.7;
                     (%)                  Mini 39.5 is a benchgap ESTIMATE
                                          (+/-6.5pp), drawn hollow

Figure 2 (quant-capability-estimate.png): first-order capability proxy per
quant = published full-precision score x top-1 token agreement. HEURISTIC,
not a measurement. Closed-frontier AA v5 scores added as reference lines
(closed models are never GGUF-quantized, so they cannot appear on any
size axis).
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL, PURPLE, GREY, DARK = (
    "#2056a9", "#bd510f", "#007567", "#6b4fa0", "#9aa5ad", "#3c4a56")
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": "#192f40", "axes.axisbelow": True})

FAMILY = {"Inkling 2 Mini": BLUE, "Inkling 2 Small": TEAL,
          "Inkling-Small": "#8a4a00", "Inkling": ORANGE}
ESTIMATED = {("Inkling 2 Mini", "hle")}
PANELS_1 = [
    ("aa_v5", "AA Index (v5.0)"),
    ("aa_v4", "AA Index (v4.1) · older version, not comparable"),
    ("deepswe", "DeepSWE v1.1 (% resolved)"),
]
PANELS_2 = [
    ("swebench_verified", "SWE-bench Verified (% resolved)"),
    ("swebench_pro_hard", "SWE-bench Pro v2 Hard (% resolved)"),
    ("gpqa", "GPQA Diamond (%)"),
    ("hle", "HLE text-only (%)"),
]
AA = {"Inkling 2 Mini": 20.1, "Inkling 2 Small": 30.6, "Inkling": 41.0}
LOCAL_EST = [(10.98, 20.1 * 0.947), (11.71, 20.1 * 0.947)]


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
        lines = [ln for ln in f if not ln.lstrip().startswith("#")]
    rows = []
    for r in csv.DictReader(lines):
        rows.append((r["model"], float(r["params_b"]) if r["params_b"] else None,
                     r["metric"], float(r["value"])))
    return rows


def closed_groups(rows, metric):
    """Closed-weights rows -> {value: [names]} (params unpublished)."""
    groups = {}
    for m, p, met, v in rows:
        if met == metric and p is None:
            groups.setdefault(v, []).append(m)
    return sorted(groups.items())


def draw_panel(ax, metric, title, rows):
    pts = [(p, v, m) for m, p, met, v in rows if met == metric and p is not None]
    grey = [(p, v) for p, v, m in pts if m not in FAMILY]
    fam = [(p, v, m) for p, v, m in pts if m in FAMILY]
    vals = [v for _, v, _ in pts] + [v for v, _ in closed_groups(rows, metric)]
    lo, hi = min(vals), max(vals)
    span = hi - lo or 1

    for v, names in closed_groups(rows, metric):
        ax.axhline(v, color=DARK, lw=1.0, ls=(0, (5, 3)), alpha=0.7, zorder=1)
        ax.text(0.99, v, " · ".join(names), transform=ax.get_yaxis_transform(),
                ha="right", va="bottom", fontsize=7, color=DARK)

    ax.scatter(*zip(*grey), s=22, color=GREY, label="open-weights comparisons", zorder=2)
    front = pareto(sorted([(p, v) for p, v, _ in pts]))
    ax.step(*zip(*front), where="post", color="#192f40", lw=1.2, ls="--",
            alpha=0.6, label="Pareto front (open weights)", zorder=1)
    for p, v, m in fam:
        est = (m, metric) in ESTIMATED
        ax.scatter([p], [v], s=55, facecolors="none" if est else FAMILY[m],
                   edgecolors=FAMILY[m], linewidths=1.6 if est else 0, zorder=3)
        # drop the label below the point when a closed-frontier line sits just above
        near_line = any(0 <= lv - v < 0.04 * span for lv, _ in closed_groups(rows, metric))
        off = (0, -14) if near_line else (0, 8)
        ha = "center"
        ax.annotate(m, (p, v), xytext=off, textcoords="offset points",
                    fontsize=8, ha=ha, color=FAMILY[m], fontweight="bold")

    ax.set_xscale("log")
    ax.set(xlabel="Total parameters (B)", title=title, xlim=(20, 3400),
           ylim=(lo - 0.07 * span, hi + 0.13 * span))
    ax.grid(True, which="both", color="#e2e8ec", lw=0.6)
    ax.tick_params(length=0, pad=6)


def fig_pareto(rows):
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9), layout="constrained")
    for ax, (metric, title) in zip(axes, PANELS_1):
        draw_panel(ax, metric, title, rows)
    axes[0].legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.savefig(ROOT / "performance-pareto.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


def fig_pareto_2(rows):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.6), layout="constrained")
    for ax, (metric, title) in zip(axes.flat, PANELS_2):
        draw_panel(ax, metric, title, rows)
    if any(m == "swebench_pro_hard" for _, _, m, _ in rows):
        axes[0, 1].text(0.03, 0.03, "no closed-weights scores published on this split",
                        transform=axes[0, 1].transAxes, fontsize=7.5, color=DARK, style="italic")
    axes[0, 0].legend(loc="lower right", frameon=False, fontsize=8.5)
    fig.savefig(ROOT / "performance-pareto-2.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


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
    for gb, est in LOCAL_EST:
        ax.scatter([gb], [est], marker="D", s=55, color=PURPLE, zorder=4)
    ax.annotate("this Mac's quants\n(est. from stock IQ3_XXS retention 94.7%)",
                (12.3, 23.2), fontsize=8, color=PURPLE, va="top")
    for v, names in closed_groups(rows, "aa_v5"):
        ax.axhline(v, color=DARK, lw=1.0, ls=(0, (5, 3)), alpha=0.7, zorder=1)
        ax.text(0.185, v, f"{' · '.join(names)} · closed, full precision",
                transform=ax.get_yaxis_transform(), ha="left", va="bottom",
                fontsize=7, color=DARK)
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
    fig_pareto_2(rows)
    fig_quant(rows)


if __name__ == "__main__":
    main()
