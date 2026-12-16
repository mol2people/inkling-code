<!-- profile=llama33-70b-ck qid=5 ts=2026-12-16T00:34:25+01:00 -->
<!-- answer -->
import math
import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    e_arr = np.asarray(e, dtype=np.float64)
    freqs_arr = np.asarray(freqs, dtype=np.float64)
    dates_arr = np.asarray(dates)
    n = int(e_arr.shape[0])
    if n == 0:
        return np.full(freqs_arr.shape, np.nan, dtype=np.float64)
    if n == 1:
        val = float(e_arr[0]) * float(e_arr[0])
        return np.full(freqs_arr.shape, val, dtype=np.float64)

    span = int(round(dates_arr[-1] - dates_arr[0]))
    L = min(int(max_lag), span)
    if L < 0:
        L = 0

    g0 = math.fsum(float(v) * float(v) for v in e_arr) / n
    sums = [0.0] * (L + 1)
    comps = [0.0] * (L + 1)
    counts = [0] * (L + 1)
    date_vals = [int(d) for d in dates_arr]
    pos = {d: i for i, d in enumerate(date_vals)}

    for i, d in enumerate(date_vals):
        ei = float(e_arr[i])
        for k in range(1, L + 1):
            j = pos.get(d + k)
            if j is not None:
                prod = ei * float(e_arr[j])
                s = sums[k]
                t = s + prod
                if abs(s) >= abs(prod):
                    comps[k] += (s - t) + prod
                else:
                    comps[k] += (prod - t) + s
                sums[k] = t
                counts[k] += 1

    g = [0.0] * (L + 1)
    g[0] = g0
    for k in range(1, L + 1):
        if counts[k]:
            g[k] = (sums[k] + comps[k]) / counts[k]
        else:
            g[k] = 0.0

    spec = np.full(freqs_arr.shape, g0, dtype=np.float64)
    for k in range(1, L + 1):
        weight = 1.0 - k / (L + 1.0)
        coeff = 2.0 * weight * g[k]
        spec = spec + coeff * np.cos(2.0 * math.pi * freqs_arr * k)
    return spec
