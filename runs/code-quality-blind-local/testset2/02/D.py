import numpy as np


def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=np.float64).ravel()
    t = np.asarray(t, dtype=np.int64).ravel()
    n = y.shape[0]
    if np.max(np.abs(y)) == 0.0:
        return -np.inf

    gaps = np.diff(t).astype(np.float64)
    if phi == 0.0:
        one_minus_q = np.ones(n - 1)
        di = np.ones(n - 1)
    else:
        # x = gap * log(phi); keep it accurate for phi close to 1
        x = gaps * np.log1p(phi - 1.0)
        q = np.exp(x)
        # 1 - q and 1 - q^2 via expm1 (stable for q near 1)
        one_minus_q = -np.expm1(x)
        di = -np.expm1(2.0 * x)

    yr = y[1:]
    ym = y[:-1]
    # residual computed as (y_i - y_{i-1}) + (1 - q_i) * y_{i-1}
    r = (yr - ym) + one_minus_q * ym

    a = abs(y[0])
    if n > 1:
        a = max(a, float(np.max(np.abs(r))))
    sumA = (y[0] / a) ** 2
    if n > 1:
        rr = r / a
        sumA = sumA + np.sum(rr * rr / di)

    logS = 2.0 * np.log(a) + np.log(sumA)
    return float(n * (logS - np.log(n)) + np.sum(np.log(di)))
