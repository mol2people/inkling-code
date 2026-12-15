#!/Users/bulat/micromamba/envs/inkling/bin/python
"""Aggregate and unblind the repeated testset2/python TUD:AI assessments."""

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

WORK = Path(__file__).resolve().parent
JUDGES = ["glm", "deepseek"]
REPEATS = [1, 2, 3]
DIMENSIONS = ["correctness", "numerics", "clarity", "efficiency", "overall"]
MODEL_NAMES = {
    "glm": "zai-org/GLM-5.3",
    "deepseek": "deepseek-ai/DeepSeek-V4.1-Flash",
}


def rank_positions(ranking):
    pos = {}
    cur = 1.0
    for group in ranking:
        p = cur + (len(group) - 1) / 2.0
        for letter in group:
            pos[letter] = p
        cur += len(group)
    return pos


def mean_or_none(xs):
    xs = list(xs)
    return statistics.mean(xs) if xs else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json-out", default=str(WORK / "summary.json"))
    ap.add_argument("--md-out", default=str(WORK / "summary-tables.md"))
    args = ap.parse_args()

    manifest = json.loads((WORK / "manifest.json").read_text())
    arms = manifest["arms"]
    checker_path = WORK / "checker-results.json"
    checker = json.loads(checker_path.read_text()) if checker_path.exists() else None
    results = {judge: {rep: {} for rep in REPEATS} for judge in JUDGES}
    bundle_by_rep = {
        rep: {x["question_key"]: x for x in json.loads((WORK / "bundles" / f"rep{rep}.json").read_text())}
        for rep in REPEATS
    }
    keys = {
        rep: json.loads((WORK / "keys" / f"rep{rep}.json").read_text())
        for rep in REPEATS
    }
    missing_results = []
    for judge in JUDGES:
        for rep in REPEATS:
            for qkey in sorted(bundle_by_rep[rep]):
                f = WORK / "results" / judge / f"rep{rep}" / (qkey.replace("/", "__") + ".json")
                if not f.exists():
                    missing_results.append((judge, rep, qkey))
                    continue
                results[judge][rep][qkey] = json.loads(f.read_text())

    qkeys = sorted(bundle_by_rep[REPEATS[0]])
    if missing_results:
        print(f"MISSING {len(missing_results)} results: {missing_results[:10]}")
        return 1

    # Flatten all blind evaluations to arm-space observations.
    # obs[(judge, rep, qkey, arm)] = metrics dict
    obs = {}
    submitted = {}  # (qkey, arm) -> bool
    for rep in REPEATS:
        for qkey in qkeys:
            item = bundle_by_rep[rep][qkey]
            mapping = keys[rep][qkey]
            for judge in JUDGES:
                parsed = results[judge][rep][qkey]["parsed"]
                rp = rank_positions(parsed["ranking"])
                for letter, arm in mapping.items():
                    s = parsed["samples"][letter]
                    is_submitted = item["samples"][letter] is not None
                    submitted[(qkey, arm)] = is_submitted
                    obs[(judge, rep, qkey, arm)] = {
                        "letter": letter,
                        "rank": rp[letter],
                        "correctness": s["correctness"],
                        "numerics": s["numerics"],
                        "clarity": s["clarity"],
                        "efficiency": s["efficiency"],
                        "overall": s["overall"],
                        "defect_level": s["defect_level"],
                        "major_defects": s["major_defects"],
                        "minor_defects": s["minor_defects"],
                        "summary": s.get("summary", ""),
                        "confidence": s.get("confidence"),
                        "no_submission": not is_submitted,
                    }

    def arm_obs(arm, judge=None, rep=None, answered_only=False, include_missing=True):
        vals = []
        for (j, r, q, a), o in obs.items():
            if a != arm:
                continue
            if judge is not None and j != judge:
                continue
            if rep is not None and r != rep:
                continue
            if answered_only and o["no_submission"]:
                continue
            if not include_missing and o["no_submission"]:
                continue
            vals.append((j, r, q, o))
        return vals

    def summarize(vals):
        scores = [o["overall"] for _, _, _, o in vals]
        ranks = [o["rank"] for _, _, _, o in vals]
        dims = {
            d: statistics.mean(o[d] for _, _, _, o in vals)
            for d in DIMENSIONS
        }
        levels = Counter(o["defect_level"] for _, _, _, o in vals)
        n = len(vals)
        return {
            "n_evals": n,
            "mean_score": statistics.mean(scores),
            "median_score": statistics.median(scores),
            "mean_rank": statistics.mean(ranks),
            "first_place_votes": sum(1 for x in ranks if x == 1.0),
            "first_place_rate": sum(1 for x in ranks if x == 1.0) / n,
            "top3_votes": sum(1 for x in ranks if x <= 3.0),
            "top3_rate": sum(1 for x in ranks if x <= 3.0) / n,
            "dims": dims,
            "defect_levels": dict(levels),
            "major_or_critical_evals": sum(1 for _, _, _, o in vals if o["defect_level"] in ("major", "critical")),
            "major_or_critical_nonmissing_evals": sum(
                1 for _, _, _, o in vals
                if o["defect_level"] in ("major", "critical") and not o["no_submission"]
            ),
            "major_defects_total": sum(len(o["major_defects"]) for _, _, _, o in vals),
            "minor_defects_total": sum(len(o["minor_defects"]) for _, _, _, o in vals),
        }

    # Aggregates per arm
    agg = {}
    for arm in arms:
        qs_answered = sorted({q for (q, a), is_sub in submitted.items() if a == arm and is_sub})
        all_vals = arm_obs(arm)
        answered_vals = arm_obs(arm, answered_only=True)
        entry = {
            "n_submitted": len(qs_answered),
            "n_questions": len(qkeys),
            "submitted_question_ids": qs_answered,
            "missing_question_ids": [q for q in qkeys if q not in qs_answered],
            "pooled": summarize(all_vals),
            "answered_only": summarize(answered_vals),
        }
        entry["pooled"]["mean_score_answered"] = entry["answered_only"]["mean_score"]
        entry["pooled"]["mean_rank_answered"] = entry["answered_only"]["mean_rank"]
        # Per judge
        entry["judges"] = {}
        for judge in JUDGES:
            j_all = arm_obs(arm, judge=judge)
            j_ans = arm_obs(arm, judge=judge, answered_only=True)
            js = summarize(j_all)
            js["mean_score_answered"] = summarize(j_ans)["mean_score"]
            js["mean_rank_answered"] = summarize(j_ans)["mean_rank"]
            entry["judges"][judge] = js
        # Per repetition
        entry["repeats"] = {}
        for rep in REPEATS:
            r_all = arm_obs(arm, rep=rep)
            entry["repeats"][str(rep)] = summarize(r_all)
        # Question-level mean (pooled across judges and repeats)
        q_means = {}
        for q in qkeys:
            vals = [o for (_, _, qq, a), o in obs.items() if qq == q and a == arm]
            q_means[q] = {
                "mean_score": statistics.mean(o["overall"] for o in vals),
                "mean_rank": statistics.mean(o["rank"] for o in vals),
                "scores": [o["overall"] for o in vals],
                "ranks": [o["rank"] for o in vals],
                "submitted": submitted[(q, arm)],
                "no_submission": not submitted[(q, arm)],
                "defect_levels": dict(Counter(o["defect_level"] for o in vals)),
                "major_defects": sorted({
                    d for o in vals for d in o["major_defects"]
                }),
                "minor_defects": sorted({
                    d for o in vals for d in o["minor_defects"]
                }),
                "summaries": sorted({o["summary"] for o in vals if o["summary"]}),
            }
        entry["per_question"] = q_means
        if checker is not None and arm in checker:
            by_q = checker[arm]
            passed = [q for q in sorted(by_q) if str(by_q[q]).startswith("PASS")]
            failed = [q for q in sorted(by_q) if str(by_q[q]).startswith("FAIL")]
            missing = [q for q in sorted(by_q) if str(by_q[q]) == "MISSING"]
            entry["checker"] = {
                "passed": len(passed),
                "attempted": len(passed) + len(failed),
                "passed_ids": passed,
                "failed_ids": failed,
                "missing_ids": missing,
            }

        # Within-judge repeat stability at the arm-question cell level.
        cell_stds, cell_ranges, score_identical, rank_identical = [], [], 0, 0
        n_cells = 0
        for judge in JUDGES:
            for q in qkeys:
                vals = [obs[(judge, rep, q, arm)] for rep in REPEATS]
                scores = [o["overall"] for o in vals]
                ranks = [o["rank"] for o in vals]
                cell_stds.append(statistics.pstdev(scores))
                cell_ranges.append(max(scores) - min(scores))
                score_identical += int(len(set(scores)) == 1)
                rank_identical += int(len(set(ranks)) == 1)
                n_cells += 1
        entry["repeat_stability"] = {
            "cells": n_cells,
            "mean_within_cell_score_sd": statistics.mean(cell_stds),
            "mean_within_cell_score_range": statistics.mean(cell_ranges),
            "max_within_cell_score_range": max(cell_ranges),
            "score_identical_cells": score_identical,
            "score_identical_rate": score_identical / n_cells,
            "rank_identical_cells": rank_identical,
            "rank_identical_rate": rank_identical / n_cells,
        }
        agg[arm] = entry

    # Per-question consensus ranking across all judge-repeat evals
    per_question = []
    for q in qkeys:
        by_arm = {}
        for arm in arms:
            vals = [obs[(j, r, q, arm)] for j in JUDGES for r in REPEATS]
            by_arm[arm] = {
                "mean_score": statistics.mean(o["overall"] for o in vals),
                "scores": [o["overall"] for o in vals],
                "mean_rank": statistics.mean(o["rank"] for o in vals),
                "submitted": submitted[(q, arm)],
            }
        live = sorted(
            [a for a in arms if by_arm[a]["submitted"]],
            key=lambda a: (-by_arm[a]["mean_score"], by_arm[a]["mean_rank"], a),
        )
        top_score = by_arm[live[0]]["mean_score"]
        top_arms = [a for a in live if abs(by_arm[a]["mean_score"] - top_score) < 1e-9]
        per_question.append({
            "question": q,
            "n_submitted": len(live),
            "n_missing": len(arms) - len(live),
            "top_arms": top_arms,
            "arms": by_arm,
        })

    # Inter-judge agreement (same repeat, question, arm)
    diffs = []
    exact_rank = 0
    both_rank_top = 0
    total_cells = 0
    for rep in REPEATS:
        for q in qkeys:
            for arm in arms:
                g = obs[("glm", rep, q, arm)]
                d = obs[("deepseek", rep, q, arm)]
                diffs.append(abs(g["overall"] - d["overall"]))
                exact_rank += int(g["rank"] == d["rank"])
                total_cells += 1
    agreement = {
        "mean_abs_score_diff": statistics.mean(diffs),
        "median_abs_score_diff": statistics.median(diffs),
        "max_abs_score_diff": max(diffs),
        "exact_rank_match_cells": exact_rank,
        "cells": total_cells,
        "exact_rank_match_rate": exact_rank / total_cells,
    }

    # Pairwise judge preference across all judge-repeat-question evaluations
    pairwise = {}
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            aw = bw = ties = 0
            for judge in JUDGES:
                for rep in REPEATS:
                    for q in qkeys:
                        ra = obs[(judge, rep, q, a)]["rank"]
                        rb = obs[(judge, rep, q, b)]["rank"]
                        if ra < rb:
                            aw += 1
                        elif rb < ra:
                            bw += 1
                        else:
                            ties += 1
            pairwise[f"{a} vs {b}"] = {a: aw, b: bw, "ties": ties}

    # Question-level score table for markdown (arms as columns, means)
    summary = {
        "judges": JUDGES,
        "models": MODEL_NAMES,
        "repeats": REPEATS,
        "n_questions": len(qkeys),
        "arms": arms,
        "arm_labels": manifest["labels"],
        "aggregate": agg,
        "agreement": agreement,
        "pairwise": pairwise,
        "per_question": per_question,
    }
    Path(args.json_out).write_text(json.dumps(summary, indent=2) + "\n")

    lines = []
    lines.append("# TUD:AI blind scientific-code assessment — testset2/python, 3 repeats\n")
    lines.append(
        "Judges: GLM `zai-org/GLM-5.3` (big) and DeepSeek `deepseek-ai/DeepSeek-V4.1-Flash`. "
        "15 `testset2/python` questions, 3 independent blind repetitions per judge "
        "(45 judge-question calls per judge; 90 evaluations per arm-question where submitted). "
        "Each repeat uses an independent label permutation (A–M). Missing submissions are scored 0 "
        "and ranked last per rubric.\n"
    )
    lines.append("## Aggregate ranking (sorted by pooled mean, missing = 0)\n")
    lines.append(
        "| Rank | Arm | Submitted | Checker | Pooled mean /100 | Answered-only /100 | Mean rank | GLM mean | DeepSeek mean | "
        "1st-place votes | Top-3 votes | Major/critical evals (non-missing) |"
    )
    lines.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    ranked = sorted(arms, key=lambda a: (-agg[a]["pooled"]["mean_score"], agg[a]["pooled"]["mean_rank"], a))
    for i, arm in enumerate(ranked, 1):
        p = agg[arm]["pooled"]
        ck = agg[arm].get("checker")
        ck_text = f"{ck['passed']}/{ck['attempted']}" if ck else "—"
        if ck and ck["failed_ids"]:
            ck_text += " (fail " + ",".join(ck["failed_ids"]) + ")"
        lines.append(
            f"| {i} | `{arm}` | {agg[arm]['n_submitted']}/15 | {ck_text} | **{p['mean_score']:.2f}** | "
            f"{p['mean_score_answered']:.2f} | {p['mean_rank']:.2f} | "
            f"{agg[arm]['judges']['glm']['mean_score']:.2f} | "
            f"{agg[arm]['judges']['deepseek']['mean_score']:.2f} | "
            f"{p['first_place_votes']}/{p['n_evals']} ({100*p['first_place_rate']:.1f}%) | "
            f"{p['top3_votes']}/{p['n_evals']} ({100*p['top3_rate']:.1f}%) | "
            f"{p['major_or_critical_nonmissing_evals']}/{p['n_evals']} |"
        )
    lines.append("\nMean rank is average tied-rank position among 13 candidates (lower is better). "
                 "Pooled mean includes 6 judge-repeat evaluations per question and scores missing answers 0. "
                 "Answered-only restricts to the questions submitted by that arm.\n")

    lines.append("## Per-judge aggregate\n")
    lines.append("| Arm | GLM pooled | GLM answered-only | GLM mean rank | DeepSeek pooled | DeepSeek answered-only | DeepSeek mean rank |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for arm in ranked:
        g = agg[arm]["judges"]["glm"]
        d = agg[arm]["judges"]["deepseek"]
        lines.append(
            f"| `{arm}` | {g['mean_score']:.2f} | {g['mean_score_answered']:.2f} | {g['mean_rank']:.2f} | "
            f"{d['mean_score']:.2f} | {d['mean_score_answered']:.2f} | {d['mean_rank']:.2f} |"
        )

    lines.append("\n## Dimensions (pooled over 90 judge-repeat-question evaluations; 0-10)\n")
    lines.append("| Arm | Correctness | Numerics | Clarity | Efficiency | Major/minor defect mentions |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for arm in ranked:
        p = agg[arm]["pooled"]
        lines.append(
            f"| `{arm}` | {p['dims']['correctness']:.2f} | {p['dims']['numerics']:.2f} | "
            f"{p['dims']['clarity']:.2f} | {p['dims']['efficiency']:.2f} | "
            f"{p['major_defects_total']} / {p['minor_defects_total']} |"
        )

    lines.append("\n## Repeat stability and judge agreement\n")
    lines.append(
        f"- Inter-judge score difference (same repeat/question/arm): mean {agreement['mean_abs_score_diff']:.2f}, "
        f"median {agreement['median_abs_score_diff']:.2f}, max {agreement['max_abs_score_diff']:.0f} points; "
        f"exact rank-position match on {agreement['exact_rank_match_cells']}/{agreement['cells']} cells "
        f"({100*agreement['exact_rank_match_rate']:.1f}%).\n"
    )
    lines.append("| Arm | Mean within-cell score SD across 3 repeats | Mean range | Score-identical cells | Rank-identical cells |")
    lines.append("|---|---:|---:|---:|---:|")
    for arm in ranked:
        st = agg[arm]["repeat_stability"]
        lines.append(
            f"| `{arm}` | {st['mean_within_cell_score_sd']:.2f} | {st['mean_within_cell_score_range']:.2f} | "
            f"{st['score_identical_cells']}/{st['cells']} ({100*st['score_identical_rate']:.1f}%) | "
            f"{st['rank_identical_cells']}/{st['cells']} ({100*st['rank_identical_rate']:.1f}%) |"
        )
    lines.append("\nRepeat cells are (judge, question, arm); each contains 3 repetitions with independent label permutations. "
                 "The 6 missing-submission cells per arm have zero score and unchanged missing rank by construction, which inflates identity rates for partial arms.\n")

    lines.append("## Per-question mean scores (pooled over 2 judges × 3 repeats; missing = 0)\n")
    header = "| Question | Submitted | " + " | ".join(f"`{a}`" for a in ranked) + " | Top arm(s) |"
    lines.append(header)
    lines.append("|---|---:|" + "---:|" * len(ranked) + "---|")
    for row in per_question:
        vals = " | ".join(f"{row['arms'][a]['mean_score']:.1f}" for a in ranked)
        lines.append(
            f"| {row['question']} | {row['n_submitted']}/13 | {vals} | {', '.join(row['top_arms'])} |"
        )

    lines.append("\n## Pairwise judge preferences (all judge × repeat × question votes; ties = same rank position)\n")
    lines.append("| Pair | First wins | Second wins | Ties |")
    lines.append("|---|---:|---:|---:|")
    for pair, counts in pairwise.items():
        a, b = pair.split(" vs ")
        lines.append(f"| `{a}` vs `{b}` | {counts[a]} | {counts[b]} | {counts['ties']} |")

    Path(args.md_out).write_text("\n".join(lines) + "\n")
    print(f"wrote {args.json_out} and {args.md_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
