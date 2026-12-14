"""Frontier clock: where the AA Index v5.0 era places the Inkling family in time.

Question answered: "the model running on this laptop performs like the labs'
best model as of when?" — answered WITHIN one index version, because AA
rescaled the index repeatedly through 2026 (v4.0 -> v4.1 -> v4.2 -> v4.3 ->
v5.0 on Oct 27) and scores are NOT comparable across versions (e.g. Gemini
3.8 Flash reads 59 on v4.1.1 in Sep but 30.5 on v5.0 in Nov).

Left panel (the time machine): every model with a published AA v5.0.x
reading, plotted against its RELEASE date. Closed labs = dark diamonds,
famous open-weights models = circles (labeled with parameter counts where
published). Inkling levels = colored horizontal lines. Points left of the
"v5.0 launch" divider are AA re-reads of older releases, not launch scores.

Right panel (the caution): frontier ceiling through 2026 as SEPARATE
segments per index version; Inkling levels span only the v5.0 segment.

Caveats: v5.0.x point releases shift scores by ~0.1-0.3; AA re-scored a
non-random subset of pre-v5 models (selection bias); effort settings move
scores by up to ~25 points; Anthropic Fable readings include the
server-side fallback; v5.0.1 vs v5.0.2 values are mixed within the band.
"""
import csv
from datetime import date
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parent
BLUE, ORANGE, TEAL, GREY, DARK = "#2056a9", "#bd510f", "#007567", "#9aa5ad", "#3c4a56"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#a7b2ba", "axes.titleweight": "bold",
                     "axes.titlepad": 12, "text.color": "#192f40", "axes.axisbelow": True})

INKLING_COLOR = {"Inkling 2 Mini": BLUE, "Inkling 2 Small": TEAL, "Inkling": ORANGE}
V5_LAUNCH = date(2026, 10, 27)
# famous open models get a name+params label
FAMOUS_OPEN = {"Qwen3.8-27B", "GLM 5.3", "GLM-5.3-Flash", "DeepSeek-V4.1-Flash-1017",
               "Muse Spark Open", "Amazon Ergo", "Tencent Hy4", "Kimi K3.1 Pro",
               "MiniMax-M3.1-Flash", "Nemotron 3.5 Super VL", "Qwen4-35B-A3B",
               "Nemotron 3 Ultra", "Mistral Large 4", "MiMo V2.6 Flash"}
# closed models in the Inkling band get labels
FAMOUS_CLOSED = {"Gemini 3.8 Flash", "Claude Haiku 5.5", "Gemini 3.5 Flash-Lite",
                 "GPT-6 Luna (max)", "Claude Fable 5.2", "GPT-6.2 Astra", "Gemini 4 Neon"}
# per-model label placement (dx, dy, ha) in points; defaults: closed above, open below
OFFSETS = {
    "GLM 5.3": (-8, 8, "right"), "Qwen3.8-Flash-Next": (0, 8, "center"),
    "DeepSeek V4 Pro": (-8, -13, "right"), "MiniMax-M3.1-Flash": (0, 8, "center"),
    "DeepSeek-V4.1-Flash-1017": (0, 8, "center"), "Mistral Large 4": (10, -13, "left"),
    "Tencent Hy4": (0, 8, "center"), "Kimi K3.1 Pro": (0, 8, "center"),
    "Amazon Ergo": (0, 8, "center"), "GPT-6 Luna (medium)": (0, -14, "center"),
    "GPT-6 Luna (max)": (9, -2, "left"), "GPT-6.2 Astra": (0, -14, "center"),
    "Qwen4-35B-A3B": (0, 8, "center"),
}


def d(s):
    return date.fromisoformat(s) if s else None


def load():
    with (ROOT / "frontier-clock.csv").open() as f:
        lines = [ln for ln in f if not ln.lstrip().startswith("#")]
    rows = []
    for r in csv.DictReader(lines):
        rows.append({"model": r["model"], "lab": r["lab"], "kind": r["kind"],
                     "params": float(r["params_b"]) if r["params_b"] else None,
                     "release": d(r["release"]), "score": float(r["score"]),
                     "version": r["version"]})
    return rows


def label_open(r):
    if r["model"] not in FAMOUS_OPEN:
        return None
    p = f" · {r['params']:.0f}B" if r["params"] else ""
    return f"{r['model']}{p}"


def fig_clock(rows):
    fig, (ax, axr) = plt.subplots(1, 2, figsize=(13.6, 5.2), layout="constrained",
                                  width_ratios=[1.55, 1])

    # ---- left: AA v5.0.x score vs release date ----
    band = [r for r in rows if r["kind"] in ("open", "closed", "inkling")]
    closed = [r for r in band if r["kind"] == "closed" and r["release"]]
    openm = [r for r in band if r["kind"] == "open" and r["release"]]
    unk = [r for r in band if not r["release"]]  # unknown release dates

    ax.scatter([r["release"] for r in closed], [r["score"] for r in closed],
               marker="D", s=42, color=DARK, label="closed labs (OpenAI · Google · Anthropic)",
               zorder=3)
    ax.scatter([r["release"] for r in openm], [r["score"] for r in openm],
               s=40, facecolors="white", edgecolors=GREY, linewidths=1.6,
               label="open weights (famous)", zorder=3)

    for r in closed:
        if r["model"] in FAMOUS_CLOSED:
            dx, dy, ha = OFFSETS.get(r["model"], (0, 8, "center"))
            ax.annotate(r["model"], (r["release"], r["score"]), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, fontsize=7.5, color=DARK)
    for r in openm:
        t = label_open(r)
        if t:
            dx, dy, ha = OFFSETS.get(r["model"], (0, -13, "center"))
            ax.annotate(t, (r["release"], r["score"]), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, fontsize=7.5,
                        color="#5a6a76")

    # Inkling levels: horizontal lines over the plotted x-range
    ink = {r["model"]: r["score"] for r in band if r["kind"] == "inkling"}
    x0, x1 = date(2026, 5, 25), date(2026, 12, 20)
    levels = [("Inkling 2 Small · 594B · 30.7", ink["Inkling 2 Small"], TEAL, 1.0),
              ("Inkling 2 Mini · 26.4B · 20.1", ink["Inkling 2 Mini"], BLUE, 1.0),
              ("Inkling gen-1 · 975B · 13.0", ink["Inkling"], ORANGE, 1.0),
              ("Inkling-Small · 276B · 12.9", ink["Inkling-Small"], ORANGE, 0.55)]
    for i, (t, v, c, a) in enumerate(levels):
        ax.hlines(v, x0, x1, color=c, lw=1.4, ls=(0, (6, 3)), alpha=a, zorder=2)
        if i in (0, 1):  # keep the right end clear for the Sep-Dec label cluster
            ax.text(x0, v + 0.35, t, ha="left", va="bottom", fontsize=8, color=c,
                    fontweight="bold")
        elif i == 3:  # coincides with gen-1's line: label it below, further left
            ax.text(date(2026, 8, 15), v - 0.4, t, ha="center", va="top",
                    fontsize=8, color=c)
        else:
            ax.text(x1, v + 0.35, t, ha="right", va="bottom", fontsize=8, color=c,
                    fontweight="bold" if a == 1.0 else "normal")

    ax.axvline(V5_LAUNCH, color="#8a97a2", lw=1.0, ls=":", zorder=1)
    ax.annotate("AA Index v5.0 launch\n(re-reads of older\nmodels to the left)",
                (V5_LAUNCH, 66.5), ha="right", va="top", fontsize=7.5, color="#5a6a76")
    # unknown-release closed models: pinned to the left edge with an arrow note
    if unk:
        for r in unk:
            if r["kind"] == "closed":
                ax.scatter([x0], [r["score"]], marker="D", s=42, facecolors="none",
                           edgecolors=DARK, linewidths=1.4, zorder=3)
                ax.annotate(f"{r['model']} · {r['score']:.0f} (date n/a)",
                            (x0, r["score"]), xytext=(8, 0), textcoords="offset points",
                            va="center", fontsize=7.5, color=DARK)
    ax.text(x1, 4.6,
            "same-index matches:  Small 30.7 ≈ Gemini 3.8 Flash (Sep 2)\n"
            "Mini 20.1 inside GPT-6 Luna's effort span 18.5–28 (Sep 22)\n"
            "gen-1 13.0 ≈ Gemini 3.5 Flash-Lite (Jul 21)",
            ha="right", va="bottom", fontsize=8, color="#192f40",
            bbox=dict(boxstyle="round,pad=0.4", fc="#f4f7f9", ec="#c6d0d8", lw=0.8))
    ax.set(xlabel="Model release date (2026)", ylabel="AA Index (v5.0.x)",
           title="Who was already at Inkling level?\nAA v5.0.x readings vs release date",
           xlim=(x0, x1), ylim=(4, 70))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15]))
    ax.tick_params(axis="x", rotation=45, length=0, pad=4, labelsize=8.5)
    ax.grid(True, color="#e2e8ec", lw=0.6)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)

    # ---- right: frontier ceiling per index version ----
    ceil = [r for r in rows if r["kind"] == "ceiling"]
    order = ["v4.0", "v4.1", "v4.1.1", "v4.2", "v4.3", "v5.0.x"]
    vmap = {"v5.0": "v5.0.x", "v5.0.1": "v5.0.x", "v5.0.2": "v5.0.x"}
    vstyle = {  # color, marker, launch date, legend span label
        "v4.0":   ("#8fa3b8", "o", date(2026, 1, 6),  "Jan 6 – Jun 15"),
        "v4.1":   ("#5b7fa6", "s", date(2026, 6, 15), "Jun 15 – Sep 1"),
        "v4.1.1": ("#3d6fa8", "^", date(2026, 9, 1),  "Sep 1 – 4"),
        "v4.2":   ("#2056a9", "D", date(2026, 9, 4),  "Sep 4 – 7"),
        "v4.3":   ("#173f7a", "v", date(2026, 9, 7),  "Sep 7 – Oct 27"),
        "v5.0.x": ("#192f40", "p", date(2026, 10, 27), "Oct 27 – Dec"),
    }
    # short names for ceiling point labels; manual placement for colliding ones
    SHORT = {"Claude Opus 5.5": "Opus 5.5", "Claude Opus 5": "Opus 5",
             "Claude Fable 5.2": "Fable 5.2", "Claude Fable 5.1": "Fable 5.1",
             "Claude Fable 5": "Fable 5", "Claude Opus 4.6": "Opus 4.6",
             "Gemini 4 Carbon": "Carbon", "Gemini 4 Neon": "Neon",
             "GPT-6.2 Astra": "Astra", "GPT-6 Astra": "Astra",
             "Gemini 3.1 Pro Preview": "Gemini 3.1 Pro"}
    LBL = {("Claude Opus 5.5", date(2026, 10, 27)): (0, -15, "center"),
           ("Gemini 4 Carbon", date(2026, 10, 28)): (10, 0, "left"),
           ("GPT-6.2 Astra", date(2026, 11, 17)): (0, -15, "center"),
           ("Claude Opus 5", date(2026, 7, 24)): (0, -15, "center"),
           ("Claude Opus 5", date(2026, 9, 7)): (0, -15, "center"),
           ("Claude Fable 5.2", date(2026, 12, 10)): (8, -14, "left"),
           ("GPT-5.2", date(2026, 1, 6)): (10, 0, "left")}
    for ver in order:
        c, mk, launch, span = vstyle[ver]
        pts = sorted((r["release"], r["score"], r["model"]) for r in ceil
                     if vmap.get(r["version"], r["version"]) == ver)
        if not pts:
            continue
        xs, ys = zip(*[(p[0], p[1]) for p in pts])
        axr.plot(xs, ys, marker=mk, color=c, lw=1.8, ms=7.5, label=f"{ver} · {span}",
                 markerfacecolor="white", markeredgecolor=c, markeredgewidth=1.6,
                 zorder=3)
        for x, y, m in pts:
            dx, dy, ha = LBL.get((m, x), (0, 10, "center"))
            axr.annotate(SHORT.get(m, m), (x, y), xytext=(dx, dy),
                         textcoords="offset points", ha=ha, fontsize=6.8, color=c,
                         zorder=4)
    for ver in order[1:]:  # version launch separators
        axr.axvline(vstyle[ver][2], color="#b6c2cc", lw=0.9, ls=":", zorder=1)
    for ver in order:  # version names above the axis (legend covers the Sep trio)
        c, mk, launch, span = vstyle[ver]
        if ver in ("v4.1.1", "v4.2", "v4.3"):
            continue
        axr.text(launch, 1.015, ver, transform=axr.get_xaxis_transform(),
                 ha="left", va="bottom", fontsize=7.5, color=c, fontweight="bold")
    axr.annotate("index versions are rescaled;\nsegments are NOT comparable",
                 (date(2026, 4, 20), 30), fontsize=8.5, color="#5a6a76", ha="center")
    for t, v, c, a in levels[:3]:
        axr.hlines(v, date(2026, 10, 20), date(2026, 12, 20), color=c,
                   lw=1.3, ls=(0, (6, 3)), alpha=0.8, zorder=1)
        axr.text(date(2026, 12, 18), v - 0.6, t.split("·")[0].strip(), ha="right",
                 va="top", fontsize=7.5, color=c)
    axr.set(xlabel="2026", ylabel="AA Index",
            title="Frontier ceiling through 2026,\nby index version",
            xlim=(date(2025, 12, 25), date(2027, 1, 5)), ylim=(5, 70))
    axr.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axr.xaxis.set_major_locator(mdates.MonthLocator())
    axr.tick_params(axis="x", length=0, pad=4, labelsize=8.5)
    axr.grid(True, color="#e2e8ec", lw=0.6)
    axr.legend(loc="lower left", frameon=False, fontsize=7.5, title="index version · live span",
               title_fontsize=7.5, handletextpad=0.4, borderaxespad=0.2)

    fig.savefig(ROOT / "frontier-clock.png", dpi=160, bbox_inches="tight", pad_inches=0.15)


def main():
    fig_clock(load())


if __name__ == "__main__":
    main()
