<!-- profile=sonnet55_low qid=2 wall=60 completion_tokens=1800 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:02Z -->

<!-- tool transcript (not submitted) -->
1-q via -expm1(dt*log(phi)) (log1p(phi-1) near 1), 1-q^2 = (1-q)(1+q), y_i - q y_{i-1} = (y_i-y_{i-1}) + (1-q) y_{i-1} to avoid cancellation. First version scaled y by max|y| (inexact division): error up to 2.2e-12 vs mpmath (80 digits) because differences of near-equal values were corrupted; fixed with exact power-of-two scaling (frexp/ldexp). Final: 300 random cases (phi in {0,.3,.9,1-1e-13..1-2^-52}, magnitudes 1e-200..1e200, gaps up to 1e6, mixed magnitudes, near-constant series) worst rel err 4e-15; all-zero gives -inf; n=1 ok.

<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=float)
    t = np.asarray(t)
    n = y.shape[0]
    m = np.max(np.abs(y))
    if m == 0.0:
        return -np.inf
    _, ex = np.frexp(m)
    z = np.ldexp(y, -int(ex))                    # exact power-of-two scaling: no overflow/underflow in squares
    S = z[0] * z[0]
    logsum = 0.0
    if n > 1:
        dt = np.diff(t).astype(float)
        phi = float(phi)
        if phi == 0.0:
            om = np.ones_like(dt)                # 1 - q
            q = np.zeros_like(dt)
        else:
            lp = np.log1p(phi - 1.0) if phi >= 0.5 else np.log(phi)
            om = -np.expm1(dt * lp)              # 1 - q, accurate near q = 1
            q = np.exp(dt * lp)
        w = (z[1:] - z[:-1]) + om * z[:-1]       # y_i - q y_{i-1} without cancellation
        d = om * (1.0 + q)                       # 1 - q^2
        S += np.sum(w * w / d)
        logsum = np.sum(np.log(om) + np.log1p(q))
    return n * (2.0 * ex * np.log(2.0) + np.log(S / n)) + logsum
