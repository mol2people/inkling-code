"""Sparsity: AA Index v5 vs ACTIVE parameters per token (MoE dimension).

active-params.png: active params/token (log x) vs AA Index v5.0.x (y).
Separates the sparsity question from total size: two models with the
same total can differ 10x in compute per token. Marker fill distinguishes
dense (filled) from MoE (open); Inkling family colored, other open models
grey. Labels give active/total. The Inkling 2 Mini loop note explains why
its per-pass 3.4B is not its per-token compute.

All active/total counts are vendor-published (verified 2026-12-14: TM
cards for the Inklings, HF cards for the rest; Qwen4-35B-A3B active is
the HF card's 3B, blog says ~3.8B). aa_v5 values as in family-performance.csv.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL, GREY, DARK = "#2056a9", "#bd510f", "#007567", "#8a97a1", "#192f40"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": DARK, "axes.axisbelow": True})

FAMILY = {"Inkling 2 Mini": BLUE, "Inkling 2 Small": TEAL,
          "Inkling-Small": "#8a4a00", "Inkling": ORANGE}
# manual label placement (dx, dy, ha) to avoid collisions
OFFSETS = {
    "Inkling 2 Mini": (0, 10, "center"),
    "Inkling-Small": (-12, -18, "right"),
    "Inkling": (0, 10, "center"),
    "Inkling 2 Small": (10, 2, "left"),
    "Qwen4-35B-A3B": (0, 10, "center"),
    "Qwen3.8-Flash-Next": (0, 10, "center"),
    "Qwen3.8-27B": (0, 10, "center"),
    "Nemotron 3.5 Super VL": (10, 5, "left"),
    "MiMo V2.6 Flash": (-8, 8, "right"),
    "GLM-5.3-Flash": (0, -16, "center"),
    "DeepSeek-V4.1-Flash-1017": (-10, 0, "right"),
    "Muse Spark Open": (10, 2, "left"),
    "Mistral Large 4": (-10, -3, "right"),
    "Tencent Hy4": (-10, 4, "right"),
    "Amazon Ergo": (-10, 4, "right"),
    "Nemotron 3 Ultra": (10, -2, "left"),
    "Gemma 4 31B": (10, -2, "left"),
}


def short(m):
    return (m.replace("-1017", "").replace("V2.6 ", "").replace("-A3B", "")
             .replace(" 2 ", " 2\n").replace("-Small", "\nSmall"))


def main():
    rows = []
    with open(ROOT / "capability-dimensions.csv") as f:
        for r in csv.DictReader(f):
            if r["active_b"] and r["aa_v5"]:
                rows.append(r)

    fig, ax = plt.subplots(figsize=(10.5, 7))
    for r in rows:
        m = r["model"]
        a, t, s = float(r["active_b"]), float(r["total_b"]), float(r["aa_v5"])
        dense = abs(a - t) < 0.5
        fam = m in FAMILY
        color = FAMILY.get(m, GREY)
        ax.scatter(a, s, s=90 if fam else 60, marker="s" if dense else "o",
                   color=color if (fam or dense) else "none",
                   edgecolors=color, linewidths=1.4,
                   alpha=0.85 if dense and not fam else 1.0, zorder=3)
        dx, dy, ha = OFFSETS.get(m, (0, 10, "center"))
        ax.annotate(f"{short(m)} · {a:g}/{t:g}B", (a, s), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, fontsize=7.6,
                    color=color if fam else "#5a6a76",
                    fontweight="bold" if fam else "normal", zorder=4,
                    linespacing=0.9)

    # Inkling Mini loop note: 3.4B/pass x 3 passes = 5.4B compute per token
    ax.plot([3.4, 5.4], [18.9, 18.9], color=BLUE, lw=1.2, marker="<", ms=4,
            markerfacecolor=BLUE, zorder=2)
    ax.plot([3.4, 3.4], [20.1, 18.9], color=BLUE, lw=0.8, ls=":", zorder=2)
    ax.text(4.4, 18.3, "looped:\n3 passes/token\n→ 5.4B compute", fontsize=7.6,
            color=BLUE, ha="center", va="top", linespacing=1.1)

    ax.set_xscale("log")
    ax.set_xticks([3, 5, 10, 20, 50])
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.xaxis.set_major_formatter(plt.ScalarFormatter())
    ax.set(xlabel="Active parameters per token (B, log scale)",
           ylabel="AA Index (v5.0.x)",
           title="Capability vs active parameters per token · the sparsity axis",
           xlim=(2.4, 90), ylim=(0, 42))
    ax.grid(True, color="#e2e8ec", lw=0.6)
    ax.text(0.99, 0.02,
            "● MoE  ■ dense · label: active/total B · Inkling family colored, other open-weights grey",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color="#5a6a76")
    fig.savefig(ROOT / "active-params.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


if __name__ == "__main__":
    main()
