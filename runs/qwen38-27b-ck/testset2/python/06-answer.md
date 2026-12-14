<!-- profile=qwen38-27b-ck qid=6 wall=180 completion_tokens=1400 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T01:24:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
valid = finite(age) & finite(sex) & edges[0] <= age < edges[-1] & sex in {0,1}.
Band index = searchsorted(edges, age, 'right') - 1 (half-open [edges[b],
edges[b+1])); with the range restriction the index always lies in [0, p-1].
Female (sex==1) -> column 0, male (sex==0) -> column 1, via bincount.
Return int64 (p,2) counts plus boolean vector true where both columns > 0.
Verified against an explicit per-observation reference on 30 random cases
(including NaN/inf ages and sexes, out-of-range ages, exact edge values) and
a hand-checked boundary case.
```

<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    """Count female/male observations in p half-open age bands.

    Bands are [edges[b], edges[b+1]); observations with non-finite age or
    sex, age outside [edges[0], edges[-1]), or sex not exactly 0 (male) or 1
    (female) are ignored. Returns an int64 (p, 2) count array with female in
    column 0 and male in column 1, plus a boolean vector true where both
    counts are positive.
    """
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1

    valid = (np.isfinite(age) & np.isfinite(sex)
             & (age >= edges[0]) & (age < edges[-1])
             & ((sex == 0) | (sex == 1)))
    counts = np.zeros((p, 2), dtype=np.int64)
    if valid.any():
        band = np.searchsorted(edges, age[valid], side='right') - 1
        sv = sex[valid]
        fem = sv == 1
        mal = sv == 0
        if fem.any():
            counts[:, 0] += np.bincount(band[fem], minlength=p)
        if mal.any():
            counts[:, 1] += np.bincount(band[mal], minlength=p)
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
