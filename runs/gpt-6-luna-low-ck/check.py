"""Return only the benchmark checker verdict for Python source on stdin."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bench import run_check

suite, qid = sys.argv[1:]
if suite not in ('coding-20', 'testset2/python'):
    raise ValueError(suite)
print(run_check(suite, int(qid), sys.stdin.read(), 300))
