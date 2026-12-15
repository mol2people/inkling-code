#!/Users/bulat/Documents/inkling-code/.micromamba/env/bin/python
"""Aggregate blind TUD:AI judge results and unblind."""

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

WORK = Path(__file__).resolve().parent
ARMS = ["swift-qwen4-12g-ck", "ud-14g-ck", "qwen4-12g-ck", "apex-14g-ck"]
JUDGES = ["glm", "deepseek"]
DIMENSIONS = ["correctness", "numerics", "clarity", "efficiency", "overall"]


def rank_positions(ranking):
    pos = {}
    cur = 1
    for group in ranking:
        p = cur + (len(group) - 1) / 2
        for L in group:
            pos[L] = p
        cur += len(group)
    return pos


def load_results(judges):
    key = json.loads((WORK / "key.json").read_text())
    bundle = json.loads((WORK / "bundle.json").read_text())
    results = defaultdict(dict)
    missing = []
    for j in judges:
        for item in bundle:
            qkey = item["question_key"]
            f = WORK / "results" / j / (qkey.replace("/", "__") + ".json")
            if not f.exists():
                missing.append((j, qkey))
                continue
            results[j][qkey] = json.loads(f.read_text())["parsed"]
    return key, bundle, results, missing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json-out", default=str(WORK / "summary.json"))
    ap.add_argument("--md-out", default=str(WORK / "summary-tables.md"))
    args = ap.parse_args()

    key, bundle, results, missing = load_results(JUDGES)
    if missing:
        print("MISSING:", missing)
        return

    # Unblind per-question table
    per_q = []
    for item in bundle:
        qkey = item["question_key"]
        row = {"question": qkey, "suite": item["suite"], "judges": {}}
        for j in JUDGES:
            p = results[j][qkey]
            rp = rank_positions(p["ranking"])
            by_arm = {}
            for L in "ABCD":
                arm = key[qkey][L]
                s = p["samples"][L]
                by_arm[arm] = {
                    "letter": L,
                    "rank": rp[L],
                    "correctness": s["correctness"],
                    "numerics": s["numerics"],
                    "clarity": s["clarity"],
                    "efficiency": s["efficiency"],
                    "overall": s["overall"],
                    "defect_level": s["defect_level"],
                    "major_defects": s["major_defects"],
                    "minor_defects": s["minor_defects"],
                    "summary": s["summary"],
                    "confidence": s["confidence"],
                }
            row["judges"][j] = {
                "samples": by_arm,
                "ranking": p["ranking"],
                "notes": p.get("notes", ""),
            }
        # consensus scores/ranks
        row["consensus"] = {}
        for arm in ARMS:
            scores = [row["judges"][j]["samples"][arm]["overall"] for j in JUDGES]
            ranks = [row["judges"][j]["samples"][arm]["rank"] for j in JUDGES]
            missing_sub = any(row["judges"][j]["samples"][arm]["defect_level"] == "critical"
                              and "No code submitted" in row["judges"][j]["samples"][arm]["major_defects"]
                              for j in JUDGES)
            row["consensus"][arm] = {
                "mean_score": statistics.mean(scores),
                "mean_rank": statistics.mean(ranks),
                "scores": scores,
                "ranks": ranks,
                "no_submission": missing_sub,
            }
        per_q.append(row)

    # Aggregate per arm per judge
    agg = {}
    for arm in ARMS:
        agg[arm] = {}
        for j in JUDGES:
            qs = [r for r in per_q]
            scores = [r["judges"][j]["samples"][arm]["overall"] for r in qs]
            ranks = [r["judges"][j]["samples"][arm]["rank"] for r in qs]
            dims = {
                d: statistics.mean(r["judges"][j]["samples"][arm][d] for r in qs)
                for d in DIMENSIONS
            }
            majors = sum(len(r["judges"][j]["samples"][arm]["major_defects"]) for r in qs)
            minors = sum(len(r["judges"][j]["samples"][arm]["minor_defects"]) for r in qs)
            levels = Counter(r["judges"][j]["samples"][arm]["defect_level"] for r in qs)
            c20_scores = [r["judges"][j]["samples"][arm]["overall"] for r in qs if r["suite"] == "coding-20"]
            ts2_scores = [r["judges"][j]["samples"][arm]["overall"] for r in qs if r["suite"] == "testset2/python"]
            wins = sum(1 for r in qs if r["judges"][j]["samples"][arm]["rank"] == 1.0)
            top2 = sum(1 for r in qs if r["judges"][j]["samples"][arm]["rank"] <= 2.0)
            answered_scores = [
                r["judges"][j]["samples"][arm]["overall"] for r in qs
                if "No code submitted" not in r["judges"][j]["samples"][arm]["major_defects"]
            ]
            agg[arm][j] = {
                "n_answered": len(answered_scores),
                "mean_score": statistics.mean(scores),
                "mean_score_answered": statistics.mean(answered_scores),
                "median_score": statistics.median(scores),
                "mean_rank": statistics.mean(ranks),
                "wins": wins,
                "top2": top2,
                "c20_mean_score": statistics.mean(c20_scores),
                "ts2_mean_score": statistics.mean(ts2_scores),
                "dims": dims,
                "major_defects": majors,
                "minor_defects": minors,
                "levels": dict(levels),
            }
        # pooled across judges (mean of judge means and per-question pooled)
        pooled_scores = [statistics.mean(r["consensus"][arm]["scores"]) for r in per_q]
        pooled_ranks = [statistics.mean(r["consensus"][arm]["ranks"]) for r in per_q]
        pooled_answered = [
            statistics.mean(r["consensus"][arm]["scores"]) for r in per_q
            if not r["consensus"][arm]["no_submission"]
        ]
        agg[arm]["pooled"] = {
            "n_answered": len(pooled_answered),
            "mean_score": statistics.mean(pooled_scores),
            "mean_score_answered": statistics.mean(pooled_answered),
            "mean_rank": statistics.mean(pooled_ranks),
            "c20_mean_score": statistics.mean(
                statistics.mean(r["consensus"][arm]["scores"])
                for r in per_q if r["suite"] == "coding-20"
            ),
            "ts2_mean_score": statistics.mean(
                statistics.mean(r["consensus"][arm]["scores"])
                for r in per_q if r["suite"] == "testset2/python"
            ),
            "wins_both": sum(1 for r in per_q
                             if all(r["judges"][j]["samples"][arm]["rank"] == 1.0 for j in JUDGES)),
            "wins_any": sum(1 for r in per_q
                            if any(r["judges"][j]["samples"][arm]["rank"] == 1.0 for j in JUDGES)),
        }

    # Agreement between judges
    exact_rank_matches = 0
    mean_abs_score_diff = []
    for r in per_q:
        arms = ARMS
        r1 = [next(iter(g)) for g in r["judges"]["glm"]["ranking"]]
        r2 = [next(iter(g)) for g in r["judges"]["deepseek"]["ranking"]]
        # compare rank positions in arm space
        if all(r["judges"]["glm"]["samples"][a]["rank"] == r["judges"]["deepseek"]["samples"][a]["rank"]
               for a in arms):
            exact_rank_matches += 1
        for a in arms:
            mean_abs_score_diff.append(abs(r["judges"]["glm"]["samples"][a]["overall"]
                                           - r["judges"]["deepseek"]["samples"][a]["overall"]))

    # Pairwise consensus preference (per judge-question votes)
    pairwise = {}
    for i, a in enumerate(ARMS):
        for b in ARMS[i + 1:]:
            a_better = b_better = ties = 0
            for r in per_q:
                for j in JUDGES:
                    ra = r["judges"][j]["samples"][a]["rank"]
                    rb = r["judges"][j]["samples"][b]["rank"]
                    if ra < rb:
                        a_better += 1
                    elif rb < ra:
                        b_better += 1
                    else:
                        ties += 1
            pairwise[f"{a} vs {b}"] = {a: a_better, b: b_better, "ties": ties}

    summary = {
        "judges": JUDGES,
        "models": {
            "glm": "zai-org/GLM-5.3",
            "deepseek": "deepseek-ai/DeepSeek-V4.1-Flash",
        },
        "n_questions": len(per_q),
        "aggregate": agg,
        "agreement": {
            "exact_rank_matches": exact_rank_matches,
            "questions": len(per_q),
            "mean_abs_score_diff": statistics.mean(mean_abs_score_diff),
        },
        "pairwise": pairwise,
        "per_question": per_q,
    }
    Path(args.json_out).write_text(json.dumps(summary, indent=2))

    lines = []
    lines.append("# TUD:AI blind code-quality assessment\n")
    lines.append("Models: GLM `zai-org/GLM-5.3`; DeepSeek `deepseek-ai/DeepSeek-V4.1-Flash` (the only DeepSeek exposed on TUD:AI; Mistral-Large-4 returned HTTP 403 'Model is blocked').\n")
    lines.append("## Per-judge aggregate (mean over 21 questions; missing answer scored 0)\n")
    lines.append("| Arm | Judge | Mean /100 (answered-only) | Mean rank | c20 / ts2 | Wins | Top-2 | Major / minor defects |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for arm in sorted(ARMS, key=lambda a: -agg[a]["pooled"]["mean_score"]):
        for j in JUDGES:
            x = agg[arm][j]
            lines.append(
                f"| `{arm}` | {j} | {x['mean_score']:.1f} ({x['mean_score_answered']:.1f}, n={x['n_answered']}) | "
                f"{x['mean_rank']:.2f} | "
                f"{x['c20_mean_score']:.1f} / {x['ts2_mean_score']:.1f} | {x['wins']} | {x['top2']} | "
                f"{x['major_defects']} / {x['minor_defects']} |"
            )
        x = agg[arm]["pooled"]
        lines.append(
            f"| **`{arm}`** | **pooled** | **{x['mean_score']:.1f} ({x['mean_score_answered']:.1f}, n={x['n_answered']})** | "
            f"**{x['mean_rank']:.2f}** | "
            f"**{x['c20_mean_score']:.1f} / {x['ts2_mean_score']:.1f}** | "
            f"{x['wins_any']} any / {x['wins_both']} both | | |"
        )
    lines.append("\n## Dimension means (pooled across judges, 0-10)\n")
    lines.append("| Arm | Correctness | Numerics | Clarity | Efficiency | Overall /100 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for arm in sorted(ARMS, key=lambda a: -agg[a]["pooled"]["mean_score"]):
        dims = {d: statistics.mean(agg[arm][j]["dims"][d] for j in JUDGES)
                for d in DIMENSIONS}
        lines.append(f"| `{arm}` | {dims['correctness']:.2f} | {dims['numerics']:.2f} | "
                     f"{dims['clarity']:.2f} | {dims['efficiency']:.2f} | {dims['overall']:.1f} |")
    lines.append("\n## Inter-judge agreement\n")
    lines.append(f"Exact same rank positions on {exact_rank_matches}/{len(per_q)} questions; "
                 f"mean absolute overall-score difference {statistics.mean(mean_abs_score_diff):.1f} points.\n")
    lines.append("## Per-question pooled scores (GLM / DeepSeek)\n")
    lines.append("| Question | " + " | ".join(f"`{a}`" for a in ARMS) + " |")
    lines.append("|---|" + "---:|" * len(ARMS))
    for r in per_q:
        cells = []
        for a in ARMS:
            sc = r["consensus"][a]["scores"]
            rk = r["consensus"][a]["ranks"]
            cells.append(f"{sc[0]}/{sc[1]} (r{rk[0]:g}/{rk[1]:g})")
        lines.append(f"| {r['question']} | " + " | ".join(cells) + " |")
    Path(args.md_out).write_text("\n".join(lines) + "\n")
    print("wrote", args.json_out, args.md_out)
    # console summary
    for arm in sorted(ARMS, key=lambda a: -agg[a]["pooled"]["mean_score"]):
        x = agg[arm]["pooled"]
        print(f"{arm:22} pooled mean={x['mean_score']:.1f} (answered {x['mean_score_answered']:.1f}) "
              f"rank={x['mean_rank']:.2f} c20={x['c20_mean_score']:.1f} ts2={x['ts2_mean_score']:.1f}")


if __name__ == "__main__":
    main()
