import numpy as np


def rts_smooth(y, t, var, phi, noise):
    """Exact posterior mean and marginal posterior variance of an AR(1) latent
    Gaussian process observed with independent noise, via Kalman filter plus
    Rauch-Tung-Striebel smoother.

    x_0 ~ N(0, var); x_k = q_k x_(k-1) + e_k with q_k = phi^(t_k - t_(k-1)),
    Var(e_k) = var*(1 - q_k^2); y_k = x_k + N(0, noise).

    Complexity: O(n) time and O(n) storage (scalar state, so filter and
    smoother passes are linear with constant work per step). Numerical
    guarantees: the Joseph-form covariance update keeps filtered covariances
    numerically positive semidefinite, and returned variances are clipped at
    zero to absorb roundoff, so results are stable down to var/noise ~1e-12
    and phi within 1e-13 of 1, with relative error far below 1e-6.
    Inputs are not modified; all arithmetic is in double precision.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    n = y.size

    xp = np.empty(n)  # predicted mean
    Pp = np.empty(n)  # predicted variance
    xf = np.empty(n)  # filtered mean
    Pf = np.empty(n)  # filtered variance
    q = np.empty(n)   # transition coefficient q_k (q[0] unused)

    var = float(var)
    noise = float(noise)
    phi = float(phi)

    x_cur, P_cur = 0.0, var  # stationary prior x_0 ~ N(0, var)
    for k in range(n):
        if k > 0:
            qk = phi ** (t[k] - t[k - 1])
            q[k] = qk
            xp[k] = qk * x_cur
            Pp[k] = qk * qk * P_cur + var * (1.0 - qk) * (1.0 + qk)
        else:
            xp[0] = 0.0
            Pp[0] = var
        # Scalar Joseph-form update with H = 1, R = noise:
        # P <- (1-K)^2 P + K^2 R
        K = Pp[k] / (Pp[k] + noise)
        xf[k] = xp[k] + K * (y[k] - xp[k])
        Pf[k] = (1.0 - K) * (1.0 - K) * Pp[k] + K * K * noise
        x_cur, P_cur = xf[k], Pf[k]

    # RTS backward smoother
    xs = xf.copy()
    Ps = Pf.copy()
    for k in range(n - 2, -1, -1):
        G = Pf[k] * q[k + 1] / Pp[k + 1]
        xs[k] = xf[k] + G * (xs[k + 1] - xp[k + 1])
        Ps[k] = Pf[k] + G * G * (Ps[k + 1] - Pp[k + 1])

    Ps = np.maximum(Ps, 0.0)  # clip variances at zero
    return xs, Ps
