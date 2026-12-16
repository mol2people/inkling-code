<!-- profile=gpt-oss-120b-ck qid=4 ts=2026-12-16T15:09:00 -->
<!-- answer -->
import numpy as np

def rcs_d2(x: np.ndarray, knots: np.ndarray):
    """Second derivative of restricted cubic spline basis.
    Returns (len(x), 2) array; column 0 uses u=knots[0], column 1 uses u=knots[1].
    """
    x = np.asarray(x, dtype=np.float64)
    knots = np.asarray(knots, dtype=np.float64)
    if knots.size != 4:
        raise ValueError('knots must have length 4')
    a, _, c, d = knots
    denom = (d - a) ** 2
    if denom == 0:
        raise ValueError('invalid knot spacing')
    # clamp x to at most d
    x_clamped = np.minimum(x, d)
    out = np.empty((x_clamped.shape[0], 2), dtype=np.float64)
    for j, u in enumerate(knots[:2]):
        term = (
            np.maximum(x_clamped - u, 0.0)
            - (d - u) / (d - c) * np.maximum(x_clamped - c, 0.0)
            + (c - u) / (d - c) * np.maximum(x_clamped - d, 0.0)
        )
        out[:, j] = 6.0 * term / denom
    # propagate NaN and infinities
    nan_mask = np.isnan(x) | np.isinf(x)
    out[nan_mask, :] = np.nan
    return out
