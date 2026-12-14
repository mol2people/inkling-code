<!-- profile=opus55-medium qid=2 wall=52 completion_tokens=3500 rounds=4 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:46:37Z -->

<!-- tool transcript (not submitted) -->
q=exp(g log phi), 1-q=-expm1(g log phi) (phi=0 handled via -inf exponent under errstate), 1-q^2=(1-q)(1+q), log(1-q^2)=log(1-q)+log1p(q). Innovation for q>0.5 rewritten (y_i-y_{i-1})+(1-q)y_{i-1} to avoid cancellation; else direct. Scale y by max|y| for 1e+-200 range. Bug found by 80-digit mpmath reference over 300 random AR-like series (phi in {0,1e-5,.3,.9,1-1e-6,1-1e-13,1-2^-52}, gaps up to 1e6, scales 1e-200..1e200): dividing by non-power-of-2 max introduced eps errors that the near-unit-root difference amplified (rel err 3e-11). Fixed with exact power-of-two ldexp scaling; worst rel err now 8e-15. All-zero -> -inf, n=1 checked.

<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t).reshape(-1)
    n = y.size
    s = np.max(np.abs(y))
    if s == 0.0:
        return -np.inf
    ex = int(np.frexp(s)[1])
    z = np.ldexp(y, -ex)                     # exact power-of-two scaling
    g = np.diff(t).astype(float)
    with np.errstate(divide='ignore'):
        L = np.log(float(phi))
    gL = g * L if phi > 0 else np.full(g.shape, -np.inf)
    q = np.exp(gL)
    om = -np.expm1(gL)                       # 1 - q, accurate near q = 1
    denom = om * (1.0 + q)                   # 1 - q^2
    a, b = z[1:], z[:-1]
    near = q > 0.5
    e = np.where(near, (a - b) + om * b, a - q * b)
    S = z[0] * z[0] + np.sum(e * e / denom)
    logdet = np.sum(np.log(om) + np.log1p(q))
    return float(n * (2.0 * ex * np.log(2.0) + np.log(S / n)) + logdet)
