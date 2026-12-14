import numpy as np

def ar1_profile(y, t, phi):
    """Profile negative log likelihood (constants omitted) of a zero-mean
    stationary Gaussian AR(1) observed at strictly increasing integer days.

    q_i = phi^(t_i - t_(i-1)); S = y_0^2 + sum_{i>=1} (y_i - q_i y_(i-1))^2 /
    (1 - q_i^2); returns n*log(S/n) + sum_{i>=1} log(1 - q_i^2), and -inf when
    every y is zero. log S is accumulated in the log domain (logsumexp) so
    series magnitudes 1e-200..1e200 stay accurate, and 1 - q^2 is formed as
    -expm1(2*gap*log(phi)) so phi within 1e-13 of 1 is cancellation-free.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t)
    if t.dtype.kind in 'iub':
        t = t.astype(np.int64)
    phi = float(phi)
    n = y.size

    logs = np.empty(n, dtype=np.float64)
    logs[0] = 2.0 * np.log(abs(y[0])) if y[0] != 0.0 else -np.inf
    l1mq2 = np.zeros(0)
    if n > 1:
        g = np.diff(t).astype(np.float64)
        if phi == 0.0:
            q = np.zeros(n - 1)
            l1mq2 = np.zeros(n - 1)
        else:
            x = g * np.log1p(phi - 1.0)
            q = np.exp(x)
            l1mq2 = np.log(-np.expm1(2.0 * x))
        r = y[1:] - q * y[:-1]
        lr = np.full(n - 1, -np.inf)
        nz = r != 0.0
        lr[nz] = np.log(np.abs(r[nz]))
        logs[1:] = 2.0 * lr - l1mq2

    m = np.max(logs)
    if not np.isfinite(m):
        logS = -np.inf                      # every term zero
    else:
        logS = m + np.log(np.sum(np.exp(logs - m)))
    return float(n * (logS - np.log(n)) + np.sum(l1mq2))