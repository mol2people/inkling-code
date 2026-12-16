<!-- profile=gemma4-26b-a4b-ck qid=9 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def rts_smooth(y, t, var, phi, noise):
    n = len(y)
    if n == 0:
        return np.array([]), np.array([])
    x_filt = np.zeros(n)
    p_filt = np.zeros(n)
    x_pred = np.zeros(n)
    p_pred = np.zeros(n)
    x_pred[0] = 0.0
    p_pred[0] = var
    K_0 = p_pred[0] / (p_pred[0] + noise**2)
    x_filt[0] = x_pred[0] + K_0 * (y[0] - x_pred[0])
    p_filt[0] = (1 - K_0)**2 * p_pred[0] + K_0**2 * noise**2
    for k in range(1, n):
        q_k = phi**(t[k] - t[k-1])
        var_e_k = var * (1 - q_k**2)
        x_pred[k] = q_k * x_filt[k-1]
        p_pred[k] = q_k**2 * p_filt[k-1] + var_e_k
        K_k = p_pred[k] / (p_pred[k] + noise**2)
        x_filt[k] = x_pred[k] + K_k * (y[k] - x_pred[k])
        p_filt[k] = (1 - K_k)**2 * p_pred[k] + K_k**2 * noise**2
    x_smooth = np.zeros(n)
    p_smooth = np.zeros(n)
    x_smooth[n-1] = x_filt[n-1]
    p_smooth[n-1] = p_filt[n-1]
    for k in range(n-2, -1, -1):
        q_next = phi**(t[k+1] - t[k])
        var_e_next = var * (1 - q_next**2)
        p_pred_next = q_next**2 * p_filt[k] + var_e_next
        C_k = p_filt[k] * q_next / p_pred_next
        x_smooth[k] = x_filt[k] + C_k * (x_smooth[k+1] - q_next * x_filt[k])
        p_smooth[k] = p_filt[k] + C_k**2 * (p_smooth[k+1] - p_pred_next)
    return x_smooth, np.maximum(p_smooth, 0)
