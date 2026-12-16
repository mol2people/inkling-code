<!-- profile=gpt-oss-120b-ck qid=9 ts=2026-12-16T15:14:00 -->
<!-- answer -->
import numpy as np

def rts_smooth(y: np.ndarray, t: np.ndarray, var: float, phi: float, noise: float):
    """Rauch‑Tung‑Striebel smoother for a scalar AR(1) latent process.
    Returns posterior means and marginal variances for each state.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.int64)
    n = y.size
    # forward pass
    means_f = np.empty(n, dtype=np.float64)
    vars_f = np.empty(n, dtype=np.float64)
    var_pred = np.empty(n, dtype=np.float64)
    # initial prediction (prior)
    mean_pred = 0.0
    var_pred[0] = var
    # update with first observation
    K = var_pred[0] / (var_pred[0] + noise)
    means_f[0] = K * y[0]
    vars_f[0] = (1.0 - K) * var_pred[0]
    # store predicted variance for each step (used in smoother)
    for i in range(1, n):
        dt = t[i] - t[i - 1]
        q = phi ** dt if phi > 0 else 0.0
        Q = var * (1.0 - q ** 2)
        # predict
        mean_pred = q * means_f[i - 1]
        var_pred[i] = q ** 2 * vars_f[i - 1] + Q
        # update
        K = var_pred[i] / (var_pred[i] + noise)
        means_f[i] = mean_pred + K * (y[i] - mean_pred)
        vars_f[i] = (1.0 - K) * var_pred[i]
    # backward RTS pass
    means_s = np.empty(n, dtype=np.float64)
    vars_s = np.empty(n, dtype=np.float64)
    means_s[-1] = means_f[-1]
    vars_s[-1] = vars_f[-1]
    for i in range(n - 2, -1, -1):
        dt = t[i + 1] - t[i]
        q = phi ** dt if phi > 0 else 0.0
        # smoothing gain
        C = q * vars_f[i] / var_pred[i + 1]
        means_s[i] = means_f[i] + C * (means_s[i + 1] - q * means_f[i])
        vars_s[i] = vars_f[i] + C ** 2 * (vars_s[i + 1] - var_pred[i + 1])
    # clip variances
    vars_s = np.clip(vars_s, 0.0, None)
    return means_s, vars_s
