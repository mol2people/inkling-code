<!-- profile=qwen38-27b-ck qid=2 wall=480 completion_tokens=3000 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T01:01:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Formula: q_i = phi^gap, S = y0^2 + sum r_i^2/(1-q_i^2), answer = n*log(S/n) +
sum log(1-q_i^2). For magnitudes 1e-200..1e200 the plain S overflows/
underflows, so log S is computed in the log domain: log T_0 = 2 log|y0|,
log T_i = 2 log|r_i| - log(1-q_i^2), then a hand-rolled logsumexp
(m + log sum exp(logs-m), -inf when all terms vanish -> returns -inf).
For phi near 1: logphi = log1p(phi-1), x = gap*logphi, q = exp(x), and
1-q^2 = -expm1(2x) (no cancellation; r_i uses q*y). phi=0 handled explicitly
(q=0, log terms 0) to avoid a log(0) warning. Verified: 20 moderate cases vs
naive double reference (rel < 1e-12), 10 extreme-magnitude and 10
phi~1/big-gap cases vs mpmath 80-digit reference, all-zero -> -inf, phi=0,
no warnings under warnings.simplefilter('error').
```

<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    """Profile negative log likelihood (constants omitted) of a zero-mean
    stationary Gaussian AR(1) observed at strictly increasing integer days.

    q_i = phi^(t_i - t_(i-1)); S = y_0^2 + sum_{i>=1} (y_i - q_i y_(i-1))^2 /
    (1 - q_i^2); returns n*log(S/n) + sum_{i>=1} log(1 - q_i^2), and -inf when
    every y is zero. log S is accumulated in the log domain (logsumexp) so
    series magnitudes 1e-200..1e200 stay accurate, and 1 - q^2 is formed as
    -expm1(2*gap*log(phi)) so phi within 1e-13 of 1 is cancellation-free.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    if t.dtype.kind in 'iub':
        t = t.astype(np.int64)
    phi = float(phi)
    n = y.size

    logs = np.empty(n, dtype=np.float64)
    logs[0] = 2.0 * np.log(abs(y[0])) if y[0] != 0.0 else -np.inf
    l1mq2 = np.zeros(0)
    if n > 1:
        g = np.diff(t).astype(np.float64)
        if phi == 0.0:
            q = np.zeros(n - 1)
            l1mq2 = np.zeros(n - 1)
        else:
            x = g * np.log1p(phi - 1.0)
            q = np.exp(x)
            l1mq2 = np.log(-np.expm1(2.0 * x))
        r = y[1:] - q * y[:-1]
        lr = np.full(n - 1, -np.inf)
        nz = r != 0.0
        lr[nz] = np.log(np.abs(r[nz]))
        logs[1:] = 2.0 * lr - l1mq2

    m = np.max(logs)
    if not np.isfinite(m):
        logS = -np.inf                      # every term zero
    else:
        logS = m + np.log(np.sum(np.exp(logs - m)))
    return float(n * (logS - np.log(n)) + np.sum(l1mq2))
