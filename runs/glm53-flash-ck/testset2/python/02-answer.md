<!-- profile=glm53-flash-ck qid=2 wall=720 completion_tokens=800 rounds=3 execs=6 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:21:44Z -->

<!-- tool transcript (not submitted) -->
q_i = exp(gap*log(phi)); 1-q_i from -expm1 keeps relative accuracy for phi within 1e-13 of 1 and log(1-q_i^2) = log(1-q) + log(2-(1-q)). The increment y_i - q_i y_(i-1) is computed as (y_i - y_(i-1)) + (1-q_i) y_(i-1) to avoid cancellation. Each squared term is evaluated in log space (logs of magnitudes, never of squares) and combined with log-sum-exp, so magnitudes 1e-200..1e200 neither overflow nor underflow; the result is n*(logS - log n) + sum log(1-q^2). All-zero y returns -inf. Verified against the naive formula on 300 random moderate cases, scale-shifted references for magnitudes 1e-300..1e200, the expm1-based reference for phi near 1 (1e-12), mixed-magnitude series, gaps to 1e6, n=1, phi=0, y0=0, all with warnings-as-errors.

<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary AR(1):
    S = y0^2 + sum_{i>=1} (y_i - q_i y_{i-1})^2/(1-q_i^2), q_i = phi^(gap),
    returns n*log(S/n) + sum_{i>=1} log(1-q_i^2); -inf for all-zero y.
    1-q_i via -expm1 for accuracy near phi = 1, log(1-q_i^2) as
    log(1-q_i)+log(2-(1-q_i)), increments via (y_i-y_{i-1})+(1-q_i)y_{i-1},
    and log-sum-exp accumulation of squared terms so magnitudes 1e-200..1e200
    stay in range. O(n) time."""
    y = np.asarray(y, dtype=float).ravel()
    t = np.asarray(t, dtype=float).ravel()
    n = y.size
    if not np.any(y != 0.0):
        return -np.inf
    if n == 1:
        return 2.0 * np.log(abs(y[0]))
    lp = np.log(phi) if phi > 0.0 else -np.inf
    g = np.diff(t)
    e = g * lp
    one_m_q = -np.expm1(e)
    with np.errstate(divide='ignore'):
        log1mq2 = np.log(one_m_q) + np.log(2.0 - one_m_q)
    d = np.diff(y) + one_m_q * y[:-1]
    logT = np.empty(n)
    logT[0] = 2.0 * np.log(abs(y[0])) if y[0] != 0.0 else -np.inf
    logT[1:] = -np.inf
    nz = d != 0.0
    logT[1:][nz] = 2.0 * np.log(np.abs(d[nz])) - log1mq2[nz]
    M = logT.max()
    with np.errstate(divide='ignore'):
        logS = M + np.log(np.exp(logT - M).sum())
    return n * (logS - np.log(n)) + log1mq2.sum()
