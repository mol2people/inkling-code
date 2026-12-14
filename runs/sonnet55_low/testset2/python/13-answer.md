<!-- profile=sonnet55_low qid=13 wall=10 completion_tokens=600 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:41:02Z -->

<!-- tool transcript (not submitted) -->
Band mask with 1e-12 tolerance (<2 points -> three NaN); manual trapezoid over selected (possibly nonuniform) freqs, applied to obs and to null rows; rows with any non-finite in-band value dropped (non-finite outside the band ignored); b<2 -> (q,NaN,NaN); se=std(ddof=1)/sqrt(b), p=(1+#(rep>=q))/(b+1). Matches np.trapezoid reference; edge cases checked with warnings as errors.

<!-- answer -->
import numpy as np

def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=float)
    P_null = np.asarray(P_null, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    band = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if band.sum() < 2:
        return float('nan'), float('nan'), float('nan')
    x = freqs[band]
    dx = np.diff(x)

    def integ(Y):                                   # trapezoid along the last axis
        return np.sum(0.5 * (Y[..., 1:] + Y[..., :-1]) * dx, axis=-1)

    q = float(integ(P_obs[band]) / delta_f)
    N = P_null[:, band]
    N = N[np.isfinite(N).all(axis=1)]
    b = N.shape[0]
    if b < 2:
        return q, float('nan'), float('nan')
    rep = integ(N) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1 + np.count_nonzero(rep >= q)) / (b + 1))
    return q, se, p
