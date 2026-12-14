"""Grade one or more bench answer files via bench.run_check (disposable copies).

Usage: python grade_check.py suite run_dir qid [qid ...]
  suite: coding-20 | testset2/python
  run_dir: e.g. runs/apex-14g-ck/coding-20
Extracts the code after the '<!-- answer -->' marker from {qid}-answer.md.
"""
import re
import sys

sys.path.insert(0, ".")
from bench import ROOT, run_check  # noqa: E402


def extract_code(answer_path):
    text = answer_path.read_text()
    marker = "<!-- answer -->"
    if marker not in text:
        raise ValueError(f"no {marker!r} in {answer_path}")
    return text[text.index(marker) + len(marker):].strip()


def main():
    suite, run_dir = sys.argv[1], ROOT / sys.argv[2]
    for qid in map(int, sys.argv[3:]):
        path = run_dir / f"{qid:02d}-answer.md"
        try:
            code = extract_code(path)
        except ValueError as e:
            print(f"[{qid:02d}] NO ANSWER MARKER ({e})")
            continue
        result = run_check(suite, qid, code, timeout=300)
        print(f"[{qid:02d}] {result}")


if __name__ == "__main__":
    main()
