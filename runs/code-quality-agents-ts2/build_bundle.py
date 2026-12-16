#!/Users/bulat/micromamba/envs/inkling/bin/python
"""Build three independent blinded bundles for testset2/python (15 questions).

All run directories under runs/ that contain at least one testset2/python
answer are included. Labels A-R (or up to Z) are shuffled independently per
question and per repetition. No metadata, transcript, timing, or checker outcome
is included.
"""

import json
import random
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
SUITE = "testset2/python"


def discover_arms():
    arms = []
    for p in sorted((ROOT / "runs").glob("*/testset2/python")):
        if not p.is_dir():
            continue
        arm = p.parents[1].name
        # Any answer file counts, including partial and legacy runs.
        if any((p / f"{q:02d}-answer.md").exists() for q in range(1, 16)):
            arms.append(arm)
    return arms


def extract_code(path):
    text = path.read_text(encoding="utf-8")
    marker = "<!-- answer -->"
    if marker not in text:
        raise ValueError(f"missing {marker} in {path}")
    code = text.split(marker, 1)[1].strip()
    if not code:
        raise ValueError(f"empty answer after marker in {path}")
    return code


def main():
    prompts = {
        int(r["id"]): r["question"]
        for r in (json.loads(line) for line in (ROOT / "benchmarks/testset2/python/prompts.jsonl").read_text().splitlines() if line.strip())
    }
    if sorted(prompts) != list(range(1, 16)):
        raise ValueError(f"unexpected testset2 ids: {sorted(prompts)}")

    arms = discover_arms()
    if len(arms) > len(string.ascii_uppercase):
        raise ValueError("too many arms for single-letter labels")
    labels = list(string.ascii_uppercase[: len(arms)])
    (WORK / "bundles").mkdir(exist_ok=True)
    (WORK / "keys").mkdir(exist_ok=True)

    manifest = {"suite": SUITE, "arms": arms, "labels": labels, "repeats": [1, 2, 3]}
    for rep in manifest["repeats"]:
        bundle = []
        key = {}
        rng = random.Random(20261216 + 1009 * rep)
        for qid in range(1, 16):
            qkey = f"{SUITE}/{qid:02d}"
            order = list(arms)
            rng.shuffle(order)
            mapping = dict(zip(labels, order))
            key[qkey] = mapping
            samples = {}
            absent = []
            for letter in labels:
                arm = mapping[letter]
                f = ROOT / "runs" / arm / SUITE / f"{qid:02d}-answer.md"
                if f.exists():
                    samples[letter] = extract_code(f)
                else:
                    samples[letter] = None
                    absent.append(arm)
            if len(absent) >= len(arms):
                raise ValueError(f"no answers for {qkey}")
            bundle.append({
                "question_key": qkey,
                "suite": SUITE,
                "qid": qid,
                "repeat": rep,
                "prompt": prompts[qid],
                "samples": samples,
            })
        (WORK / "bundles" / f"rep{rep}.json").write_text(json.dumps(bundle, indent=2) + "\n")
        (WORK / "keys" / f"rep{rep}.json").write_text(json.dumps(key, indent=2) + "\n")
        print(f"rep{rep}: {len(bundle)} questions, {len(arms)} arms, labels {labels[0]}-{labels[-1]}")

    (WORK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("arms:", ", ".join(arms))
    total_answers = sum(1 for arm in arms for q in range(1, 16) if (ROOT / "runs" / arm / SUITE / f"{q:02d}-answer.md").exists())
    print("submitted answers:", total_answers, "/", len(arms) * 15)


if __name__ == "__main__":
    main()
