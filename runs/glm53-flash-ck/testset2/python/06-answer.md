<!-- profile=glm53-flash-ck qid=6 wall=240 completion_tokens=400 rounds=2 execs=3 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:22:42Z -->

<!-- tool transcript (not submitted) -->
Validity mask keeps finite age and sex, sex exactly 0 or 1, and age in [edges[0], edges[-1]); band index from searchsorted(edges, age, side='right') - 1 so half-open bands put internal edges in the upper band and the last edge is excluded; female/male tallies via bincount into int64 columns (female 0, male 1); both-positive boolean returned. Verified against a per-observation reference, boundary ages at internal and final edges, invalid sex values, non-finite entries, and empty input.

<!-- answer -->
import numpy as np


def band_counts(age, sex, edges):
    """Counts of observations in the p half-open bands [edges[b], edges[b+1])
    with 0 male / 1 female, as int64 array (p, 2) (female column 0, male
    column 1), plus a boolean vector True where both counts are positive.
    Ignores non-finite age or sex, ages outside [edges[0], edges[-1]), and
    sexes other than exactly 0 or 1."""
    a = np.asarray(age, dtype=float).ravel()
    s = np.asarray(sex, dtype=float).ravel()
    e = np.asarray(edges, dtype=float).ravel()
    p = e.size - 1
    valid = (np.isfinite(a) & np.isfinite(s)
             & (a >= e[0]) & (a < e[-1]) & ((s == 0.0) | (s == 1.0)))
    av = a[valid]
    sv = s[valid]
    idx = np.searchsorted(e, av, side='right') - 1
    female = sv == 1.0
    counts = np.zeros((p, 2), dtype=np.int64)
    counts[:, 0] = np.bincount(idx[female], minlength=p)[:p]
    counts[:, 1] = np.bincount(idx[~female], minlength=p)[:p]
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
