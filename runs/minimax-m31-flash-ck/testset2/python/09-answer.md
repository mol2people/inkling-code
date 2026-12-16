<!-- profile=minimax-m31-flash-ck qid=9 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import math

import numpy as np


def rts_smooth(y, t, var, phi, noise):
    """Rauch-Tung-Striebel smoother for a stationary Gaussian AR(1).

    The latent process satisfies x_0 ~ N(0, var), x_k = q_k x_(k-1) + e_k
    with q_k = phi^(t_k - t_(k-1)) and Var(e_k) = var (1 - q_k^2), and the
    observations are y_k = x_k + N(0, noise).  The function returns the exact
    posterior mean and marginal posterior variance of every x_k given all
    observations.

    A Kalman filter with the covariance update in Joseph form is followed by
    the RTS backward recursion (the smoothed covariance uses the predicted
    variance P_{k+1|k}, as required by the backward conditional); the factors
    q_k and 1 - q_k^2 are formed with log1p/expm1 so that phi within 1e-13 of
    1 stays accurate, and returned variances are clipped at zero.  Cost is
    O(n) time and O(n) memory.
    """
    y = np.asarray(y, dtype=np.float64).ravel()
    t = np.asarray(t, dtype=np.float64).ravel()
    n = y.size
    var = float(var)
    noise = float(noise)
    phi = float(phi)

    dt = np.diff(t)
    if phi == 0.0:
        x = np.full(dt.shape, -np.inf)
    else:
        x = dt * math.log1p(phi - 1.0)
    with np.errstate(over='ignore', under='ignore', invalid='ignore'):
        q = np.exp(x)
        omq = -np.expm1(x)
        proc = var * omq * (1.0 + q)          # var (1 - q^2)

    xf = np.zeros(n)
    Pf = np.zeros(n)
    xp = np.zeros(n)
    Pp = np.zeros(n)

    m = 0.0
    P = var
    for k in range(n):
        if k > 0:
            qk = q[k - 1]
            m = qk * xf[k - 1]
            P = qk * qk * Pf[k - 1] + proc[k - 1]
        xp[k] = m
        Pp[k] = P
        S = P + noise
        K = P / S
        xf[k] = m + K * (y[k] - m)
        Pf[k] = (1.0 - K) ** 2 * P + K * K * noise   # Joseph form

    ms = xf.copy()
    Vs = Pf.copy()
    for k in range(n - 2, -1, -1):
        J = Pf[k] * q[k] / Pp[k + 1]
        ms[k] = xf[k] + J * (ms[k + 1] - xp[k + 1])
        Vs[k] = Pf[k] + J * J * (Vs[k + 1] - Pp[k + 1])

    return ms, np.maximum(Vs, 0.0)
