"""Quantization fidelity across the Inkling family (Mini -> Small -> full Inkling).

Extends GemmaChat docs/model-selection-2026-12-13/fidelity.png (Inkling 2 Mini
quants only) across the family:

  Inkling 2 Mini   26.4B total,  3.4B active  (gen 2, looped)
  Inkling-Small    276B total, 12B active      (gen 1; quant sizes published,
                                               no fidelity numbers -> not drawn)
  Inkling 2 Small  594B total, 17B active      (gen 2)
  Inkling          975B total, 41B active      (gen 1 flagship, "the full one";
                                               top-1 retention published, KLD
                                               only as an image -> not drawn)

Panel 1: mean KL divergence vs GGUF size (log-log), the two models with
         published KLD ladders (Mini: Unsloth + Eaddario; Small: Unsloth).
Panel 2: top-1 token agreement vs GGUF size (log x), all three models with
         published agreement numbers, including the full 975B Inkling.

Caveats: KL references and calibration slices differ per source (per-row
`reference` in the CSV); the 975B retention is reported per bit band vs BF16
(1-bit = 74.2-77.4%, plotted at the UD-IQ1_S size with the range shown),
while Mini/Small agreement is vs the lossless Q8 GGUF. Cross-model
comparisons are indicative, not exact.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL = "#2056a9", "#bd510f", "#007567"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": "#192f40", "axes.axisbelow": True})

FAM = [  # (model, color, legend label)
    ("Inkling 2 Mini", BLUE, "Inkling 2 Mini · 26.4B"),
    ("Inkling 2 Small", TEAL, "Inkling 2 Small · 594B"),
    ("Inkling", ORANGE, "Inkling · 975B (full)"),
]

# Locally served quants, sizes measured from disk (stat, 14 Dec 2026):
#   ~/models/Inkling-2-Mini-APEX-NanoPlus     10.98 GB
#   ~/models/Inkling-pi-adapted-NanoPlus      10.98 GB (same file size)
#   ~/models/Inkling-pi-adapted-UD            11.71 GB
LOCALS = [  # (gb, label)
    (10.98, "NanoPlus ×2\n(base + pi-adapted)"),
    (11.71, "pi-adapted\nUD-IQ3_XXS"),
]
MARK = "#6b4fa0"


def mark_locals(ax, lx, ly):
    """Vertical size markers for the locally served quants + one shared label."""
    for gb, _ in LOCALS:
        ax.axvline(gb, color=MARK, lw=1.2, ls=(0, (4, 3)), alpha=0.8, zorder=1)
    ax.annotate("this Mac's quants\nNanoPlus ×2 · 11.0 GB\nUD-IQ3_XXS · 11.7 GB",
                (lx, ly), ha="left", va="top", fontsize=7.5, color=MARK)


def load():
    with (ROOT / "quant-pareto.csv").open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["gb"] = float(r["gb"])
        r["kld"] = float(r["mean_kld"]) if r["mean_kld"] else None
        r["top1"] = float(r["top1_pct"]) if r["top1_pct"] else None
    return rows


def sorted_pts(rows, model, source, key):
    pts = [r for r in rows if r["model"] == model and r["source"] == source and r[key] is not None]
    return sorted(pts, key=lambda r: r["gb"])


def label_ends(ax, pts, key, dx=6):
    for i in (0, len(pts) - 1):
        ax.annotate(pts[i]["quant"], (pts[i]["gb"], pts[i][key]),
                    xytext=(dx, 4), textcoords="offset points", fontsize=8)


def draw(rows, log, out):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.0), layout="constrained")

    # Panel 1: mean KLD, Mini + Small-594B
    ax = axes[0]
    for model, color, label in FAM[:2]:
        pts = sorted_pts(rows, model, "unsloth", "kld")
        ax.plot([p["gb"] for p in pts], [p["kld"] for p in pts],
                "o-", color=color, lw=1.8, ms=4.5, label=label)
        label_ends(ax, pts, "kld")
    e = sorted_pts(rows, "Inkling 2 Mini", "eaddario", "kld")
    ax.plot([p["gb"] for p in e], [p["kld"] for p in e], "o--", color=BLUE,
            lw=1.0, ms=3, alpha=0.55, label="Mini · Eaddario (F16 ref)")
    if log:
        ax.set_xscale("log"), ax.set_yscale("log")
        ax.set_xlim(7.5, 500)
        ax.annotate("fits on this Mac\n(24 GB)", (9.0, 0.32), fontsize=8.5, color="#007567")
        ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    else:
        ax.set_xlim(0, 900), ax.set_ylim(0, 0.105)
        ax.annotate("fits on this Mac (24 GB)", (8.5, 0.002), fontsize=8.5,
                    color="#007567", va="bottom")
        ax.legend(loc="upper right", frameon=False, fontsize=8.5)
    ax.axvspan(8, 17.6, color="#e4f3ed", zorder=0)
    ax.set(xlabel="GGUF size (GB)", ylabel="Mean KL divergence",
           title="KLD · where published")
    mark_locals(ax, 30, 0.062) if not log else mark_locals(ax, 24, 0.075)

    # Panel 2: top-1 agreement, all three incl. the full 975B
    ax = axes[1]
    for model, color, label in FAM:
        source = "unsloth-guide" if model == "Inkling" else "unsloth"
        pts = sorted_pts(rows, model, source, "top1")
        ax.plot([p["gb"] for p in pts], [p["top1"] for p in pts],
                "o-" if model != "Inkling" else "o--", color=color,
                lw=1.8, ms=4.5, label=label)
        label_ends(ax, pts, "top1")
    if log:
        ax.set_xscale("log")
        ax.set_xlim(7.5, 1200)
        ax.annotate("1-bit Inkling (975B):\n74.2–77.4% vs BF16", (280, 71.5),
                    fontsize=8.5, color=ORANGE)
        ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    else:
        ax.set_xlim(0, 1000)
        ax.annotate("1-bit Inkling (975B):\n74.2–77.4% vs BF16", (450, 72),
                    fontsize=8.5, color=ORANGE)
        ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.axvspan(8, 17.6, color="#e4f3ed", zorder=0)
    ax.set(xlabel="GGUF size (GB)", ylabel="Top-1 token agreement (%)",
           title="Top-1 agreement · all published", ylim=(70, 101))
    mark_locals(ax, 30, 87) if not log else mark_locals(ax, 30, 98)

    for ax in axes:
        ax.grid(True, which="both", color="#e2e8ec", lw=0.6)
        ax.tick_params(length=0, pad=6)
    fig.savefig(ROOT / out, dpi=160, bbox_inches="tight", pad_inches=0.15)


def main():
    rows = load()
    draw(rows, log=True, out="quant-pareto.png")
    draw(rows, log=False, out="quant-pareto-linear.png")


if __name__ == "__main__":
    main()
