import math
import numpy as np


def rts_smooth(y, t, var, phi, noise):
    # y: (n,) observations; t: (n,) strictly increasing times (days)
    # var: initial x_0 variance; phi in (0,1); noise: observation variance
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t, dtype=float).reshape(-1)
    n = y.size
    logphi = math.log(phi)

    # q[k] = phi^(t[k]-t[k-1]) for k>=1; q[0] unused
    q = np.ones(n)
    for k in range(1, n):
        q[k] = math.exp((t[k] - t[k - 1]) * logphi)

    m_filt = np.zeros(n)
    P_filt = np.zeros(n)
    m_pred = np.zeros(n)
    P_pred = np.zeros(n)
    m_pred[0] = 0.0
    P_pred[0] = var

    # Kalman filter; Joseph-form covariance update
    for k in range(n):
        K = P_pred[k] / (P_pred[k] + noise)
        m_f = m_pred[k] + K * (y[k] - m_pred[k])
        P_f = (1.0 - K) * (1.0 - K) * P_pred[k] + K * K * noise
        m_filt[k] = m_f
        P_filt[k] = P_f
        if k + 1 < n:
            q_next = q[k + 1]
            m_pred[k + 1] = q_next * m_filt[k]
            P_pred[k + 1] = q_next * q_next * P_filt[k] + var * (1.0 - q_next * q_next)

    # Rauch-Tung-Striebel smoother (backward pass)
    m_s = m_filt.copy()
    P_s = P_filt.copy()
    for k in range(n - 2, -1, -1):
        J = P_filt[k] * q[k + 1] / P_pred[k + 1]
        m_s[k] = m_filt[k] + J * (m_s[k + 1] - m_pred[k + 1])
        P_s[k] = P_filt[k] + J * (P_s[k + 1] - P_pred[k + 1]) * J

    P_s = np.maximum(P_s, 0.0)
    return m_s, P_s
