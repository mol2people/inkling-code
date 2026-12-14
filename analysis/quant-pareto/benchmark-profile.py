"""Benchmark profile: Inkling 2 Mini vs its 27-31B size class, 9 tests.

benchmark-profile.png: 3x3 grid, one panel per benchmark, 5 bars each.
Each panel carries a one-line note on what the test measures. All values
are published numbers (Thinking Machines comparison table in the Inkling
2 Mini card; GPQA/HLE use vendor self-reports where they disagree with
third-party runs - see footnote). Sources verified 2026-12-14 by a
research pass: TM model cards, NVIDIA/Gemma/Meta/Qwen cards.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
BLUE, GREY, DARK = "#2056a9", "#aeb9c2", "#192f40"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 14, "text.color": DARK, "axes.axisbelow": True})

MODELS = ["Inkling 2 Mini", "Qwen3.8-27B", "Nemotron 3.5 Super VL",
          "Muse Glimmer", "Gemma 4 31B"]
TICKS = ["Mini", "Qwen\n27B", "Nemotron\n3.5", "Glimmer", "Gemma\n31B"]

PANELS = [  # (key, title, what-it-measures note)
    ("swe_verified", "SWE-bench Verified", "resolves real GitHub issues in a repo sandbox"),
    ("swe_pro_hard", "SWE-bench Pro v2 Hard", "harder commercial-grade issues (Scale AI split)"),
    ("deepswe", "DeepSWE v1.1", "agentic coding: long tasks, mini-swe-agent harness"),
    ("tbench21", "Terminal-Bench 2.1", "end-to-end terminal work in a container (Terminus)"),
    ("frontiercode", "FrontierCode v2.0", "long-horizon coding in a real repo (Cognition)"),
    ("mcp_atlas", "MCP Atlas (Public)", "tool use across Model Context Protocol servers"),
    ("browsecomp", "BrowseComp", "web research: find hard-to-locate facts by browsing"),
    ("gpqa", "GPQA Diamond", "graduate-level science QA; web search cannot solve it"),
    ("hle_text", "HLE, text-only", "frontier multi-disciplinary reasoning, no tools"),
]


def main():
    vals = {}  # (model, key) -> value
    with open(ROOT / "benchmark-profile.csv") as f:
        for r in csv.DictReader(f):
            vals[(r["model"], r["benchmark"])] = float(r["value"])

    fig, axes = plt.subplots(3, 3, figsize=(12.5, 10.5))
    for ax, (key, title, note) in zip(axes.flat, PANELS):
        ys = [vals[(m, key)] for m in MODELS]
        colors = [BLUE if i == 0 else GREY for i in range(5)]
        bars = ax.bar(range(5), ys, color=colors, width=0.68, zorder=3)
        for b, y in zip(bars, ys):
            ax.text(b.get_x() + b.get_width() / 2, y + 1.2, f"{y:.1f}",
                    ha="center", va="bottom", fontsize=8.5,
                    color=DARK, fontweight="bold" if y == max(ys) else "normal")
        ax.set(title=title, ylim=(0, 106), xticks=range(5), xticklabels=TICKS)
        ax.tick_params(axis="x", length=0, pad=2, labelsize=8.5)
        ax.tick_params(axis="y", labelsize=8.5)
        ax.grid(True, axis="y", color="#e2e8ec", lw=0.6)
        ax.text(0.5, 1.0, note, transform=ax.transAxes, ha="center", va="bottom",
                fontsize=7.8, color="#5a6a76", style="italic")
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE),
               plt.Rectangle((0, 0), 1, 1, color=GREY)]
    fig.legend(handles, ["Inkling 2 Mini (26.4B)", "size class: Qwen3.8-27B · Nemotron 3.5 Super VL · Muse Glimmer · Gemma 4 31B"],
               loc="lower center", ncol=2, frameon=False, fontsize=9.5,
               bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Inkling 2 Mini vs its size class · 9 benchmark dimensions",
                 fontsize=14, fontweight="bold", y=0.985)
    fig.text(0.5, 0.935,
             "all values lab-published; SWE-bench Verified for Qwen/Gemma is Thinking Machines' third-party bash-only run "
             "(Qwen and Google publish none); GPQA uses vendor self-reports (Qwen card 89.2 vs TM 90.5)",
             ha="center", fontsize=8, color="#5a6a76")
    fig.tight_layout(rect=(0, 0.045, 1, 0.925))
    fig.savefig(ROOT / "benchmark-profile.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


if __name__ == "__main__":
    main()
