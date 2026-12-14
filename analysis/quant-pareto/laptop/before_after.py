"""Illustrative benchmark transfer under quantization, from estimates.csv."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent
COLORS = {"Inkling 2 Mini": "#00776B", "Qwen3.8 27B": "#B75227", "Qwen4 35B": "#275DB8"}
INK, MUTED, BG = "#142D40", "#60707A", "#FAFAF7"


def main(book=None):
    with (ROOT / "estimates.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    groups = {}
    for row in rows:
        for field in ("before", "after", "low", "high"):
            row[field] = float(row[field]) if row[field].strip() else None
        groups.setdefault((row["model"], row["quant"], row["kind"]), []).append(row)
    if not groups:
        raise ValueError("estimates.csv has no data rows")

    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": MUTED,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, axes = plt.subplots(len(groups), 1, figsize=(13, 9), squeeze=False,
                             gridspec_kw={"height_ratios": [len(g) + 1.2 for g in groups.values()]})
    fig.patch.set_facecolor(BG)
    fig.subplots_adjust(left=.25, right=.68, top=.79, bottom=.17, hspace=.65)
    deltas = [r[k] - r["before"] for r in rows for k in ("after", "low", "high") if r[k] is not None]
    bound = max(1, max(abs(v) for v in deltas) * 1.15)
    fig.text(.79, .805, "BEFORE → AFTER", fontsize=9, color=MUTED, ha="right", fontweight="bold")
    fig.text(.92, .805, "CHANGE", fontsize=9, color=MUTED, ha="right", fontweight="bold")
    fig.text(.94,.941,"03 / 07",ha="right",size=11,color=MUTED)
    fig.text(.075, .965, "What does compression cost?", fontsize=26, fontweight="bold", va="top")
    fig.text(.075, .897, "Published reference → compressed score (%)", fontsize=13, color=MUTED)
    fig.text(.075, .854, "The last two groups estimate untested files. Pi and Swift are separate checkpoints.", fontsize=10.5, color=MUTED)

    for ax, ((model, quant, kind), data) in zip(axes.flat, groups.items()):
        color = COLORS.get(model, INK)
        n = len(data)
        ax.set_facecolor(BG)
        ax.set_xlim(-bound, bound)
        ax.set_ylim(-.6, n - .15)
        ax.invert_yaxis()
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_yticks(range(n), [r["benchmark"] for r in data], fontsize=11, color=INK)
        ax.tick_params(axis="y", length=0, pad=15)
        ax.axvline(0, color=INK, lw=1, alpha=.65)
        ax.tick_params(axis="x", length=0, labelsize=9, pad=7)
        ax.grid(axis="x", color="#DEE4E2", linewidth=.7)
        ax.set_axisbelow(True)
        ax.text(0, 1.08, model, transform=ax.transAxes, fontsize=14,
                color=color, fontweight="bold", va="bottom")
        ax.text(1, 1.08, f"{quant} · {kind}", transform=ax.transAxes, fontsize=10,
                color=MUTED, ha="right", va="bottom")
        for y, row in enumerate(data):
            low, high, before, after = (row[k] for k in ("low", "high", "before", "after"))
            if low is not None and high is not None:
                ax.plot([low - before, high - before], [y, y], color=color, alpha=.35, lw=7, solid_capstyle="round", zorder=2)
            delta = after - before
            ax.plot([0, delta], [y, y], color=color, lw=1.3, zorder=3)
            ax.scatter([delta], [y], s=48, color=color, zorder=5)
            trans = ax.get_yaxis_transform()
            ax.text(1.29, y, f"{before:.2f} → {after:.2f}", transform=trans, fontsize=10, color=INK, ha="right", va="center", clip_on=False)
            ax.text(1.56, y, f"{delta:+.2f}", transform=trans, fontsize=10, color=color, ha="right", va="center", clip_on=False)
    axes[-1, 0].set_xlabel("Change in benchmark score (percentage points)", fontsize=10, labelpad=10)
    legend = [Line2D([0], [0], marker="o", color="none", markerfacecolor=INK,
                     markeredgecolor=INK, markersize=7, label="Change from reference"),
              Line2D([0], [0], color=INK, alpha=.3, lw=6, solid_capstyle="round",
                     label="Adjacent quant scores")]
    fig.legend(handles=legend, loc="lower left", bbox_to_anchor=(.075, .052),
               ncol=2, frameon=False, fontsize=10, columnspacing=2.2)
    fig.text(.075, .027, "Shading spans the two neighboring builds. It does not measure uncertainty about the local score.",
             fontsize=9.5, color=MUTED)
    if book is not None: book.savefig(fig)
    for suffix in ("pdf", "png"):
        fig.savefig(ROOT / f"before_after.{suffix}", dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    main()
