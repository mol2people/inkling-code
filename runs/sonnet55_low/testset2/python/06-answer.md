<!-- profile=sonnet55_low qid=6 wall=10 completion_tokens=450 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:56Z -->

<!-- tool transcript (not submitted) -->
Mask finite age/sex, sex in {0,1}, age in [edges0,edges-1); band by searchsorted(side=right)-1; bincount of band*2+col with col 0=female(sex 1), 1=male. Checked against a loop reference with edge ages (18, 40, 120, -1, NaN, inf, sex 0.5/2/NaN), empty input, bool sex.

<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=float)
    sex = np.asarray(sex, dtype=float)
    edges = np.asarray(edges, dtype=float)
    p = edges.shape[0] - 1
    keep = np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
    keep &= (age >= edges[0]) & (age < edges[-1])
    band = np.searchsorted(edges, age[keep], side='right') - 1
    col = (sex[keep] == 0).astype(np.int64)          # female -> column 0, male -> column 1
    counts = np.bincount(band * 2 + col, minlength=2 * p).astype(np.int64).reshape(p, 2)
    return counts, (counts > 0).all(axis=1)
