<!-- profile=dsv41-flash-ck qid=6 wall=145 completion_tokens=240 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:26:19Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Filtered to finite age/sex with sexes exactly 0 or 1 and ages in
[edges[0], edges[-1]); assigned bands with searchsorted(edges, age, side='right') - 1
for half-open [edges[b], edges[b+1]); counted with bincount into int64 (p,2) with female
column 0 and male column 1. Tested boundary values, NaN/inf, invalid sex, int/empty inputs,
input preservation.
```

<!-- answer -->
import numpy as np


def band_counts(age, sex, edges):
    """Count observations by half-open age band and sex (0 male, 1 female).

    Complexity: O(n log p + p) time and O(n + p) memory; returns int64 counts of shape
    (p, 2) with female in column 0 and a boolean vector where both counts are positive.
    """
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    ok = (
        np.isfinite(age)
        & np.isfinite(sex)
        & (age >= edges[0])
        & (age < edges[-1])
        & ((sex == 0.0) | (sex == 1.0))
    )
    if np.any(ok):
        av = age[ok]
        sv = sex[ok]
        bands = np.searchsorted(edges, av, side="right") - 1
        fem = sv == 1.0
        mal = sv == 0.0
        counts[:, 0] = np.bincount(bands[fem], minlength=p)[:p]
        counts[:, 1] = np.bincount(bands[mal], minlength=p)[:p]
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
