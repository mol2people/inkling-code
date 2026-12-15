import math
import numpy as np

def rts_smooth(y, t, var, phi, noise):
    """Exact posterior mean and marginal variance for the AR(1) RTS model.

    Uses a forward Kalman filter with Joseph-form covariance updates and a backward
    RTS smoother. Precision is double precision; returned variances are clipped at zero.
    """
    y = np.asarray(y, dtype=float)
    t = np.asarray(t, dtype=float)
    n = y.size
    log_phi = math.log(phi)
    q = np.zeros(n)
    q2 = np.zeros(n)
    e_var = np.zeros(n)
    for k in range(1, n):
        a = log_phi * (t[k] - t[k - 1])
        q[k] = math.exp(a)
        q2[k] = math.exp(2.0 * a)
        e_var[k] = var * (-math.expm1(2.0 * a))
    filt_mean = np.empty(n)
    filt_cov = np.empty(n)
    pred_mean = np.empty(n)
    pred_cov = np.empty(n)
    pred_mean[0] = 0.0
    pred_cov[0] = var
    s = pred_cov[0] + noise
    k_gain = pred_cov[0] / s
    filt_mean[0] = k_gain * y[0]
    filt_cov[0] = (1.0 - k_gain) * (1.0 - k_gain) * pred_cov[0] + k_gain * k_gain * noise
    filt_cov[0] = max(filt_cov[0], 0.0)
    for k in range(1, n):
        pred_mean[k] = q[k] * filt_mean[k - 1]
        pred_cov[k] = q2[k] * filt_cov[k - 1] + e_var[k]
        pred_cov[k] = max(pred_cov[k], 0.0)
        s = pred_cov[k] + noise
        k_gain = pred_cov[k] / s
        filt_mean[k] = pred_mean[k] + k_gain * (y[k] - pred_mean[k])
        filt_cov[k] = (1.0 - k_gain) * (1.0 - k_gain) * pred_cov[k] + k_gain * k_gain * noise
        filt_cov[k] = max(filt_cov[k], 0.0)
    smoothed_mean = filt_mean.copy()
    smoothed_var = filt_cov.copy()
    for k in range(n - 2, -1, -1):
        gain = filt_cov[k] * q[k + 1] / pred_cov[k + 1]
        smoothed_mean[k] = filt_mean[k] + gain * (smoothed_mean[k + 1] - pred_mean[k + 1])
        smoothed_var[k] = filt_cov[k] + gain * (smoothed_var[k + 1] - pred_cov[k + 1]) * gain
        smoothed_var[k] = max(smoothed_var[k], 0.0)
    return smoothed_mean, smoothed_var
