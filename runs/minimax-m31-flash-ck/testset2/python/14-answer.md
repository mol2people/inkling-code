<!-- profile=minimax-m31-flash-ck qid=14 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    """Refine the period of the highest spectral peak by a parabolic fit.

    The first index attaining the maximum of P is located; if it is an end
    point the period is returned unchanged, otherwise the unique parabola
    through the three surrounding points (frequency as abscissa) is fitted
    and its vertex is used.  A non-finite or non-negative leading coefficient
    or a vertex outside the closed interval spanned by the three frequencies
    leaves the period unchanged, otherwise the reciprocal of the vertex
    frequency is returned.

    The fit is done on frequencies centred at the middle point, which keeps
    the Vandermonde system well conditioned.  Cost is O(n) for the scan.
    """
    P = np.atleast_1d(np.asarray(P, dtype=np.float64))
    periods = np.atleast_1d(np.asarray(periods, dtype=np.float64))
    freqs = np.atleast_1d(np.asarray(freqs, dtype=np.float64))

    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return float(periods[i])

    xs = freqs[i - 1:i + 2] - freqs[i]
    ys = P[i - 1:i + 2]
    vander = np.column_stack((xs * xs, xs, np.ones(3)))
    try:
        coef = np.linalg.solve(vander, ys)
    except np.linalg.LinAlgError:
        return float(periods[i])
    a, b = float(coef[0]), float(coef[1])
    if not np.isfinite(a) or not np.isfinite(b) or a >= 0.0:
        return float(periods[i])

    vertex = freqs[i] - b / (2.0 * a)
    if not np.isfinite(vertex):
        return float(periods[i])
    lo = float(np.min(freqs[i - 1:i + 2]))
    hi = float(np.max(freqs[i - 1:i + 2]))
    if vertex < lo or vertex > hi:
        return float(periods[i])
    return float(1.0 / vertex)
