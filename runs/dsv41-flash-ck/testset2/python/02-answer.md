<!-- profile=dsv41-flash-ck qid=2 wall=240 completion_tokens=330 rounds=2 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:27:10Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Scaled y by max|y| to keep squares finite for magnitudes 1e-200..1e200 and added
2 n log(scale) to the result. Computed log phi via log1p(phi-1), q = exp(z), and
1 - q^2 = -expm1(z) * (1 + q) to avoid cancellation near phi=1; handled phi=0 and all-zero y.
Verified against high-precision Decimal computations for phi=0.999999, 1-1e-13 and 1-1e-16
(relative error ~5e-16), plus scaling invariance and n=1/all-zero cases.
```

<!-- answer -->
import numpy as np


def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary AR(1).

    Complexity: O(n) time and O(n) memory. Scaling y by max|y| keeps squares finite
    across 1e-200..1e200, and expm1/log1p give accurate 1 - phi^(2*gap) near phi = 1.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    phi = float(phi)
    n = y.size
    scale = np.max(np.abs(y))
    if scale == 0.0:
        return -np.inf
    ys = y / scale
    if n > 1:
        gaps = np.diff(t)
        if phi == 0.0:
            q = np.zeros(n - 1, dtype=np.float64)
            omq2 = np.ones(n - 1, dtype=np.float64)
        else:
            z = gaps * np.log1p(phi - 1.0)
            q = np.exp(z)
            omq2 = (-np.expm1(z)) * (1.0 + q)
        resid = ys[1:] - q * ys[:-1]
        S = ys[0] * ys[0] + np.sum(resid * resid / omq2)
        logterms = float(np.sum(np.log(omq2)))
    else:
        S = ys[0] * ys[0]
        logterms = 0.0
    return float(n * np.log(S / n) + logterms + 2.0 * n * np.log(scale))
