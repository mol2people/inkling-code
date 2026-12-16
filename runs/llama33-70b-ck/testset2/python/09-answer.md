<!-- profile=llama33-70b-ck qid=9 ts=2026-12-16T00:34:22+01:00 -->
<!-- answer -->
import numpy as np


def rts_smooth(y, t, var, phi, noise):
    y_arr = np.asarray(y, dtype=np.float64)
    t_arr = np.asarray(t)
    n = y_arr.size
    if n == 0:
        return np.empty(0, dtype=np.float64), np.empty(0, dtype=np.float64)

    var = float(var)
    phi = float(phi)
    noise = float(noise)

    if phi < 0.5:
        log_phi = np.log(phi)
    else:
        log_phi = np.log1p(phi - 1.0)

    mean_pred = np.empty(n, dtype=np.float64)
    var_pred = np.empty(n, dtype=np.float64)
    mean_filt = np.empty(n, dtype=np.float64)
    var_filt = np.empty(n, dtype=np.float64)
    qs = np.ones(n, dtype=np.float64)
    process_var = np.zeros(n, dtype=np.float64)

    for k in range(n):
        if k == 0:
            mp = 0.0
            pp = var
        else:
            dt = float(t_arr[k] - t_arr[k - 1])
            log_q = dt * log_phi
            q = np.exp(log_q)
            q2 = np.exp(2.0 * log_q)
            omq2 = -np.expm1(2.0 * log_q)
            qv = var * omq2
            qs[k] = q
            process_var[k] = qv
            mp = q * mean_filt[k - 1]
            pp = q2 * var_filt[k - 1] + qv

        mean_pred[k] = mp
        var_pred[k] = pp

        s = pp + noise
        k_gain = pp / s
        one_minus_k = noise / s

        mean_filt[k] = mp + k_gain * (y_arr[k] - mp)
        var_filt[k] = (
            one_minus_k * pp * one_minus_k
            + k_gain * noise * k_gain
        )

    mean_smooth = np.empty(n, dtype=np.float64)
    var_smooth = np.empty(n, dtype=np.float64)
    mean_smooth[-1] = mean_filt[-1]
    var_smooth[-1] = var_filt[-1]

    for k in range(n - 2, -1, -1):
        q = qs[k + 1]
        pf = var_filt[k]
        pp_next = var_pred[k + 1]
        if pp_next > 0.0:
            gain = pf * q / pp_next
            var_smooth[k] = (
                pf * (process_var[k + 1] / pp_next)
                + gain * gain * var_smooth[k + 1]
            )
        else:
            gain = 0.0
            var_smooth[k] = pf
        mean_smooth[k] = mean_filt[k] + gain * (
            mean_smooth[k + 1] - mean_pred[k + 1]
        )

    np.maximum(var_smooth, 0.0, out=var_smooth)
    return mean_smooth, var_smooth
