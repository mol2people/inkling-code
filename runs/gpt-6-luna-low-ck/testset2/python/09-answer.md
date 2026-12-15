<!-- profile=gpt-6-luna-low-ck qid=9 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def rts_smooth(y, t, var, phi, noise):
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    n = y.size
    filtered_mean = np.empty(n, dtype=np.float64)
    filtered_var = np.empty(n, dtype=np.float64)
    pred_mean = np.empty(n, dtype=np.float64)
    pred_var = np.empty(n, dtype=np.float64)
    pred_mean[0] = 0.0
    pred_var[0] = float(var)
    for k in range(n):
        innovation_var = pred_var[k] + noise
        gain = pred_var[k] / innovation_var
        filtered_mean[k] = pred_mean[k] + gain * (y[k] - pred_mean[k])
        filtered_var[k] = ((1.0 - gain) ** 2) * pred_var[k] + gain * gain * noise
        if k + 1 < n:
            logq = (int(t[k + 1]) - int(t[k])) * np.log(float(phi))
            q = np.exp(logq)
            pred_mean[k + 1] = q * filtered_mean[k]
            pred_var[k + 1] = q * q * filtered_var[k] + float(var) * (-np.expm1(2.0 * logq))
    smooth_mean = filtered_mean.copy()
    smooth_var = filtered_var.copy()
    for k in range(n - 2, -1, -1):
        logq = (int(t[k + 1]) - int(t[k])) * np.log(float(phi))
        q = np.exp(logq)
        gain = filtered_var[k] * q / pred_var[k + 1]
        smooth_mean[k] += gain * (smooth_mean[k + 1] - pred_mean[k + 1])
        smooth_var[k] += gain * gain * (smooth_var[k + 1] - pred_var[k + 1])
    return smooth_mean, np.maximum(smooth_var, 0.0)
