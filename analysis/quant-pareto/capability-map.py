"""Capability map: knowledge (GPQA Diamond) vs agentic coding (SWE-bench Verified).

capability-map.png: no size axis, so closed frontier models can be points
too. Dashed quadrant lines at 90/80 give the reading grid. Provenance is
mixed (each lab's own harness); GLM 5.2 SWE-bench Verified is Epoch AI's
independent run (Zhipu publishes none on this split); Kimi K2.6 and
DeepSeek V4 Pro are vendor self-reports (thinking/max effort). All values
verified 2026-12-14 from model cards / Epoch AI.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL, DARK = "#2056a9", "#bd510f", "#007567", "#192f40"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": DARK, "axes.axisbelow": True})

FAMILY = {"Inkling 2 Mini": BLUE, "Inkling 2 Small": TEAL, "Inkling": ORANGE}
OFFSETS = {  # dx, dy, ha
    "Inkling 2 Mini": (-10, -4, "right"),
    "Inkling 2 Small": (0, 11, "center"),
    "Inkling": (0, -16, "center"),
    "Qwen3.8-27B": (0, -16, "center"),
    "Gemma 4 31B": (8, -2, "left"),
    "Muse Glimmer": (8, 4, "left"),
    "Nemotron 3.5 Super VL": (0, 10, "center"),
    "Nemotron 3 Ultra": (0, -16, "center"),
    "Kimi K2.6": (-12, 6, "right"),
    "DeepSeek V4 Pro": (-8, -16, "right"),
    "GLM 5.2": (8, 4, "left"),
    "Gemini 3.1 Pro": (0, -16, "center"),
    "Claude Fable 5": (0, 11, "center"),
    "GPT-5.6 Sol": (8, -2, "left"),
}


def main():
    rows = []
    with open(ROOT / "capability-dimensions.csv") as f:
        for r in csv.DictReader(f):
            if r["gpqa"] and r["swe_verified"]:
                rows.append(r)

    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    ax.axvline(90, color="#c6d0d8", lw=0.9, ls=(0, (5, 4)), zorder=1)
    ax.axhline(80, color="#c6d0d8", lw=0.9, ls=(0, (5, 4)), zorder=1)
    ax.text(89.8, 96.3, "GPQA 90", fontsize=7.5, color="#8a97a1", ha="right", va="top")
    ax.text(72.5, 80.4, "SWE-bench 80", fontsize=7.5, color="#8a97a1", va="bottom")

    for r in rows:
        m, kind = r["model"], r["kind"]
        x, y = float(r["gpqa"]), float(r["swe_verified"])
        if kind == "family":
            c = FAMILY[m]
            ax.scatter(x, y, s=110, color=c, zorder=4)
            dx, dy, ha = OFFSETS.get(m, (0, 11, "center"))
            ax.annotate(m, (x, y), xytext=(dx, dy), textcoords="offset points",
                        ha=ha, fontsize=8.2, color=c, fontweight="bold", zorder=5)
        elif kind == "open":
            ax.scatter(x, y, s=55, facecolors="none", edgecolors="#5a6a76",
                       linewidths=1.5, zorder=3)
            dx, dy, ha = OFFSETS.get(m, (0, 11, "center"))
            ax.annotate(m, (x, y), xytext=(dx, dy), textcoords="offset points",
                        ha=ha, fontsize=7.6, color="#5a6a76", zorder=5)
        else:  # closed frontier
            ax.scatter(x, y, s=60, marker="D", color="#3c4a56", zorder=4)
            dx, dy, ha = OFFSETS.get(m, (0, 11, "center"))
            ax.annotate(m, (x, y), xytext=(dx, dy), textcoords="offset points",
                        ha=ha, fontsize=7.6, color="#3c4a56", zorder=5)

    ax.set(xlabel="GPQA Diamond (% correct) · graduate-level science QA",
           ylabel="SWE-bench Verified (% resolved) · real GitHub issues",
           title="Knowledge vs agentic coding · where Inklings sit among labs and open models",
           xlim=(72.5, 97), ylim=(42, 97))
    ax.grid(True, color="#e2e8ec", lw=0.6)
    handles = [plt.Line2D([], [], ls="", marker="o", color=BLUE, label="Inkling family"),
               plt.Line2D([], [], ls="", marker="o", markerfacecolor="none",
                          markeredgecolor="#5a6a76", label="open weights, other labs"),
               plt.Line2D([], [], ls="", marker="D", color="#3c4a56", label="closed frontier")]
    ax.legend(handles=handles, loc="upper left", frameon=False, fontsize=8.5)
    ax.text(0.99, 0.01, "GLM 5.2 SWE-bench Verified = Epoch AI independent run (Zhipu publishes none); "
            "Kimi K2.6 / DeepSeek V4 Pro = vendor self-reports",
            transform=ax.transAxes, fontsize=7.3, color="#5a6a76", ha="right", va="bottom")
    fig.savefig(ROOT / "capability-map.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


if __name__ == "__main__":
    main()
