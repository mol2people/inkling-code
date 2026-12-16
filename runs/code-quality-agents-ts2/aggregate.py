#!/Users/bulat/micromamba/envs/inkling/bin/python
"""Aggregate and unblind the 3-rep flash agent blind evaluations on testset2/python."""

import argparse
import json
import math
import re
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
JUDGES = ["flash"]
REPEATS = [1, 2, 3]
DIMENSIONS = ["correctness", "numerics", "clarity", "efficiency", "overall"]

ARM_META = {
    # Local
    "ud-14g-ck": {"group": "local", "ram": "14G (~11.6 GiB)", "notes": "Inkling 2 Mini Pi UD"},
    "qwen4-12g-ck": {"group": "local", "ram": "12G", "notes": "Qwen4-35B-A3B IQ3_XXS"},
    "apex-14g-ck": {"group": "local", "ram": "14G (~11.3 GiB)", "notes": "Inkling 2 Mini Pi Apex"},
    "swift-qwen4-12g-ck": {"group": "local", "ram": "12G", "notes": "Swift-Qwen4-35B-A3B"},
    "swift-qwen38-nanoplus-17g-ck": {"group": "local", "ram": "17G", "notes": "Swift-1.5-Qwen3.8 NanoPlus"},
    "qwen38-ud-iq3xxs-15g-ck": {"group": "local", "ram": "15G (57k ctx)", "notes": "Qwen3.8-27B UD-IQ3_XXS"},
    "apex-14g": {"group": "local", "ram": "14G (~11.3 GiB)", "notes": "Legacy wording, blind"},
    "ud-14g": {"group": "local", "ram": "14G (~11.6 GiB)", "notes": "Legacy wording, blind, 5q only"},
    # TUD:AI
    "dsv41-flash-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "DeepSeek-V4.1-Flash (max)"},
    "glm53-flash-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "GLM-5.3-Flash (med)"},
    "qwen38-27b-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "Qwen3.8-27B (med)"},
    "minimax-m31-flash-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "MiniMax-M3.1-Flash"},
    "llama33-70b-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "Llama-3.3-70B-Instruct (5-batch rerun)"},
    "gemma4-26b-a4b-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "Gemma-4-26B-A4B-it"},
    "gpt-oss-120b-ck": {"group": "tudai", "ram": "remote (0 GB)", "notes": "gpt-oss-120b"},
    # Other remote
    "sonnet55_low": {"group": "other_remote", "ram": "remote (0 GB)", "notes": "Sonnet 5.5 (low)"},
    "opus55-medium": {"group": "other_remote", "ram": "remote (0 GB)", "notes": "Opus 5.5 (med, aborted at q08)"},
    "gpt-6-luna-low-ck": {"group": "other_remote", "ram": "remote (0 GB)", "notes": "GPT-6 Luna (low)"},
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


def pearson_r(xs, ys):
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    denx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    deny = math.sqrt(sum((y - my) ** 2 for y in ys))
    if denx == 0 or deny == 0:
        return None
    return num / (denx * deny)


def read_arm_wall_stats(arm):
    ts2_dir = ROOT / "runs" / arm / "testset2/python"
    walls = []
    toks = []
    for q in range(1, 16):
        f = ts2_dir / f"{q:02d}-answer.md"
        if not f.exists():
            continue
        head = f.read_text(errors="ignore")[:500]
        m = re.search(r"wall=([0-9.]+)s", head)
        if m:
            walls.append(float(m.group(1)))
        m2 = re.search(r"completion_tokens=(\d+)", head)
        if m2:
            toks.append(int(m2.group(1)))
    if not walls:
        return None
    return {
        "n_wall": len(walls),
        "wall_sum_s": round(sum(walls), 1),
        "wall_median_s": round(statistics.median(walls), 1),
        "tok_sum": sum(toks),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json-out", default=str(WORK / "summary.json"))
    ap.add_argument("--md-out", default=str(WORK / "summary-tables.md"))
    args = ap.parse_args()

    manifest = json.loads((WORK / "manifest.json").read_text())
    arms = manifest["arms"]
    checker = json.loads((WORK / "checker-results.json").read_text())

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

    if missing_results:
        print(f"MISSING {len(missing_results)} results: {missing_results[:10]}")
        return 1

    qkeys = sorted(bundle_by_rep[REPEATS[0]])

    obs = {}
    submitted = {}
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

    def arm_obs(arm, rep=None, answered_only=False):
        vals = []
        for (j, r, q, a), o in obs.items():
            if a != arm:
                continue
            if rep is not None and r != rep:
                continue
            if answered_only and o["no_submission"]:
                continue
            vals.append((j, r, q, o))
        return vals

    def summarize(vals):
        scores = [o["overall"] for _, _, _, o in vals]
        ranks = [o["rank"] for _, _, _, o in vals]
        dims = {d: statistics.mean(o[d] for _, _, _, o in vals) for d in DIMENSIONS}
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

    agg = {}
    for arm in arms:
        qs_answered = sorted({q for (q, a), is_sub in submitted.items() if a == arm and is_sub})
        all_vals = arm_obs(arm)
        answered_vals = arm_obs(arm, answered_only=True)
        entry = {
            "meta": ARM_META.get(arm, {"group": "unknown", "ram": "—", "notes": ""}),
            "wall_stats_ts2": read_arm_wall_stats(arm),
            "n_submitted": len(qs_answered),
            "n_questions": len(qkeys),
            "submitted_question_ids": qs_answered,
            "missing_question_ids": [q for q in qkeys if q not in qs_answered],
            "pooled": summarize(all_vals),
            "answered_only": summarize(answered_vals),
        }
        entry["pooled"]["mean_score_answered"] = entry["answered_only"]["mean_score"]
        entry["pooled"]["mean_rank_answered"] = entry["answered_only"]["mean_rank"]
        entry["repeats"] = {str(rep): summarize(arm_obs(arm, rep=rep)) for rep in REPEATS}

        q_means = {}
        for q in qkeys:
            vals = [obs[("flash", r, q, arm)] for r in REPEATS]
            q_means[q] = {
                "mean_score": statistics.mean(o["overall"] for o in vals),
                "mean_rank": statistics.mean(o["rank"] for o in vals),
                "scores": [o["overall"] for o in vals],
                "ranks": [o["rank"] for o in vals],
                "submitted": submitted[(q, arm)],
                "no_submission": not submitted[(q, arm)],
                "defect_levels": dict(Counter(o["defect_level"] for o in vals)),
                "major_defects": sorted({d for o in vals for d in o["major_defects"]}),
                "minor_defects": sorted({d for o in vals for d in o["minor_defects"]}),
                "summaries": sorted({o["summary"] for o in vals if o["summary"]}),
            }
        entry["per_question"] = q_means

        by_q = checker[arm]
        passed = [q for q in sorted(by_q) if str(by_q[q]).startswith("PASS")]
        failed = [q for q in sorted(by_q) if str(by_q[q]).startswith("FAIL")]
        missing = [q for q in sorted(by_q) if str(by_q[q]) == "MISSING"]
        entry["checker"] = {
            "passed": len(passed),
            "attempted": len(passed) + len(failed),
            "pass_rate_of_15": len(passed) / 15.0,
            "pass_rate_of_attempted": len(passed) / (len(passed) + len(failed)) if (passed or failed) else 0.0,
            "passed_ids": passed,
            "failed_ids": failed,
            "missing_ids": missing,
        }

        cell_stds, cell_ranges, score_identical, rank_identical = [], [], 0, 0
        sub_cell_stds, sub_cell_ranges = [], []
        for q in qkeys:
            vals = [obs[("flash", rep, q, arm)] for rep in REPEATS]
            scores = [o["overall"] for o in vals]
            ranks = [o["rank"] for o in vals]
            sd = statistics.pstdev(scores)
            rng = max(scores) - min(scores)
            cell_stds.append(sd)
            cell_ranges.append(rng)
            if submitted[(q, arm)]:
                sub_cell_stds.append(sd)
                sub_cell_ranges.append(rng)
            score_identical += int(len(set(scores)) == 1)
            rank_identical += int(len(set(ranks)) == 1)
        entry["repeat_stability"] = {
            "cells": len(qkeys),
            "submitted_cells": len(sub_cell_stds),
            "mean_within_cell_score_sd": statistics.mean(cell_stds),
            "mean_within_cell_score_range": statistics.mean(cell_ranges),
            "submitted_mean_score_sd": statistics.mean(sub_cell_stds) if sub_cell_stds else 0.0,
            "submitted_mean_score_range": statistics.mean(sub_cell_ranges) if sub_cell_ranges else 0.0,
            "max_within_cell_score_range": max(cell_ranges),
            "score_identical_cells": score_identical,
            "rank_identical_cells": rank_identical,
        }
        agg[arm] = entry

    # Correlations with checker pass rates
    ans_means = [agg[a]["answered_only"]["mean_score"] for a in arms]
    pooled_means = [agg[a]["pooled"]["mean_score"] for a in arms]
    ck_attempted = [agg[a]["checker"]["pass_rate_of_attempted"] for a in arms]
    ck_15 = [agg[a]["checker"]["pass_rate_of_15"] for a in arms]
    correlations = {
        "r_answered_mean_vs_checker_attempted": pearson_r(ans_means, ck_attempted),
        "r_pooled_mean_vs_checker_15": pearson_r(pooled_means, ck_15),
    }

    per_question = []
    for q in qkeys:
        by_arm = {}
        for arm in arms:
            vals = [obs[("flash", r, q, arm)] for r in REPEATS]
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

    summary = {
        "judges": JUDGES,
        "repeats": REPEATS,
        "n_questions": len(qkeys),
        "arms": arms,
        "arm_labels": manifest["labels"],
        "correlations": correlations,
        "aggregate": agg,
        "per_question": per_question,
    }
    Path(args.json_out).write_text(json.dumps(summary, indent=2) + "\n")

    def fmt_ck(arm):
        ck = agg[arm]["checker"]
        s = f"{ck['passed']}/{ck['attempted']}"
        if ck["failed_ids"]:
            s += " (fail " + ",".join(ck["failed_ids"]) + ")"
        return s

    def render_table(title, arm_list, include_wall=False):
        out = [f"## {title}\n"]
        if include_wall:
            out.append(
                "| Rank | Arm | Submitted | Checker | Pooled /100 | Answered-only /100 | Mean rank | "
                "1st-place | Top-3 | Major/crit (non-miss) | Wall sum / med (ts2) | RAM |"
            )
            out.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        else:
            out.append(
                "| Rank | Arm | Submitted | Checker | Pooled /100 | Answered-only /100 | Mean rank | "
                "1st-place | Top-3 | Major/crit (non-miss) | Notes |"
            )
            out.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")

        sorted_arms = sorted(
            arm_list,
            key=lambda a: (-agg[a]["pooled"]["mean_score"], agg[a]["pooled"]["mean_rank"], a),
        )
        for i, arm in enumerate(sorted_arms, 1):
            p = agg[arm]["pooled"]
            ao = agg[arm]["answered_only"]
            meta = agg[arm]["meta"]
            base = (
                f"| {i} | `{arm}` | {agg[arm]['n_submitted']}/15 | {fmt_ck(arm)} | "
                f"**{p['mean_score']:.2f}** | {ao['mean_score']:.2f} | {p['mean_rank']:.2f} | "
                f"{p['first_place_votes']}/{p['n_evals']} | {p['top3_votes']}/{p['n_evals']} | "
                f"{p['major_or_critical_nonmissing_evals']}/{p['n_evals']}"
            )
            if include_wall:
                ws = agg[arm]["wall_stats_ts2"]
                wtxt = f"{ws['wall_sum_s']:.0f}s / {ws['wall_median_s']:.1f}s" if ws else "—"
                out.append(f"{base} | {wtxt} | {meta['ram']} |")
            else:
                out.append(f"{base} | {meta['notes']} |")
        return "\n".join(out) + "\n"

    lines = [
        "# Blind `flash`-agent scientific-code re-judging — `testset2/python`, 18 arms × 3 repeats\n",
        "45 blind evaluations (15 questions × 3 independent label permutations `A`–`R`) via `flash` subagents (`run_workflow`). "
        "Missing submissions are scored 0 and ranked last. Correlation across all 18 arms: "
        f"answered-only mean vs checker pass fraction `r = {correlations['r_answered_mean_vs_checker_attempted']:.3f}`; "
        f"pooled mean vs checker pass/15 `r = {correlations['r_pooled_mean_vs_checker_15']:.3f}`.\n",
    ]

    local_arms = [a for a in arms if ARM_META[a]["group"] == "local"]
    tudai_arms = [a for a in arms if ARM_META[a]["group"] == "tudai"]
    other_arms = [a for a in arms if ARM_META[a]["group"] == "other_remote"]
    complete_arms = [a for a in arms if agg[a]["n_submitted"] == 15]
    partial_arms = [a for a in arms if agg[a]["n_submitted"] < 15]

    lines.append(render_table("Local models (separated)", local_arms, include_wall=True))
    lines.append(render_table("TUD:AI models (separated)", tudai_arms, include_wall=False))
    lines.append(render_table("Other remote baselines", other_arms, include_wall=False))
    lines.append(render_table("All complete arms (15/15 submitted)", complete_arms, include_wall=False))
    lines.append(render_table("All partial arms (<15 submitted)", partial_arms, include_wall=False))

    ranked_all = sorted(arms, key=lambda a: (-agg[a]["pooled"]["mean_score"], agg[a]["pooled"]["mean_rank"], a))
    lines.append("## Dimensions (0–10) & within-cell repeat stability (3 permutations)\n")
    lines.append("| Arm | Correctness | Numerics | Clarity | Efficiency | Major/minor mentions | Submitted cell SD (mean) | Submitted range (mean) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for arm in ranked_all:
        p = agg[arm]["pooled"]
        st = agg[arm]["repeat_stability"]
        lines.append(
            f"| `{arm}` | {p['dims']['correctness']:.2f} | {p['dims']['numerics']:.2f} | "
            f"{p['dims']['clarity']:.2f} | {p['dims']['efficiency']:.2f} | "
            f"{p['major_defects_total']} / {p['minor_defects_total']} | "
            f"{st['submitted_mean_score_sd']:.2f} | {st['submitted_mean_score_range']:.2f} |"
        )

    lines.append("\n## Per-question mean scores (3 repeats, missing = 0)\n")
    lines.append("| Question | Sub | " + " | ".join(f"`{a}`" for a in ranked_all) + " |")
    lines.append("|---|---:|" + "---:|" * len(ranked_all))
    for row in per_question:
        vals = " | ".join(f"{row['arms'][a]['mean_score']:.1f}" for a in ranked_all)
        lines.append(f"| {row['question']} | {row['n_submitted']}/18 | {vals} |")

    Path(args.md_out).write_text("\n".join(lines) + "\n")
    print(f"wrote {args.json_out} and {args.md_out}")
    print(f"r_answered={correlations['r_answered_mean_vs_checker_attempted']:.3f}, r_pooled={correlations['r_pooled_mean_vs_checker_15']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
