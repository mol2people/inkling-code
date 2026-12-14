import numpy as np

def rcs_d2(x, knots):
    x = np.asarray(x, dtype=float).reshape(-1)
    k = np.asarray(knots, dtype=float)
    c, d = k[2], k[3]
    fin = np.isfinite(x)
    xc = np.minimum(np.where(fin, x, d), d)
    out = np.zeros((x.size, 2))
    s = 6.0 / (d - k[0]) ** 2
    for j in range(2):
        u = k[j]
        # exact simplification of the bracket on each interval:
        # [u,c): x-u ; [c,d): (c-u)(d-x)/(d-c) ; otherwise 0
        v = np.where(xc < c, np.maximum(xc - u, 0.0), (c - u) * (d - xc) / (d - c))
        out[:, j] = s * v
    out[xc >= d] = 0.0
    out[~fin] = np.nan
    return out