<!-- profile=opus55-medium qid=6 wall=16 completion_tokens=900 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:48:09Z -->

<!-- tool transcript (not submitted) -->
Mask finite age/sex, sex exactly 0 or 1 (float compare, so 1.0/True accepted, 0.5 dropped), age in [e0, e_last); band = searchsorted(edges, age, 'right')-1; female->col 0, male->col 1 via np.add.at into int64 (p,2); both = both columns > 0. Hand-checked case covering left-closed/right-open boundaries, top edge excluded, NaN/inf age, NaN and 0.5 sex; empty input.

<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=float).reshape(-1)
    sex = np.asarray(sex, dtype=float).reshape(-1)
    edges = np.asarray(edges, dtype=float).reshape(-1)
    p = edges.size - 1
    ok = (np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
          & (age >= edges[0]) & (age < edges[-1]))
    b = np.searchsorted(edges, age[ok], side='right') - 1
    col = np.where(sex[ok] == 1, 0, 1)
    counts = np.zeros((p, 2), dtype=np.int64)
    np.add.at(counts, (b, col), 1)
    return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)
