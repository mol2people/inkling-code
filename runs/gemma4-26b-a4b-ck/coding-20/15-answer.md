<!-- profile=gemma4-26b-a4b-ck qid=15 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def reml(y, X, A, D, s):
    n, p = X.shape
    V = np.exp(s) * A + D
    L = np.linalg.cholesky(V)
    
    def solve_lower(L_mat, b_vec):
        size = L_mat.shape[0]
        x = np.zeros_like(b_vec, dtype=float)
        for i in range(size):
            s_val = 0.0
            for j in range(i):
                s_val += L_mat[i, j] * x[j]
            x[i] = (b_vec[i] - s_val) / L_mat[i, i]
        return x

    y_white = solve_lower(L, y)
    X_white = np.zeros((n, p))
    for j in range(p):
        X_white[:, j] = solve_lower(L, X[:, j])
        
    Q_r, R = np.linalg.qr(X_white, mode='reduced')
    resid_white_sq_norm = np.sum(y_white**2) - np.sum((Q_r.T @ y_white)**2)
    log_det_V = 2 * np.sum(np.log(np.diag(L)))
    log_det_X_V_inv_X = 2 * np.sum(np.log(np.abs(np.diag(R))))
    
    term1 = (n - p) * 0.5 * np.log(2 * np.pi)
    term2 = 0.5 * log_det_V
    term3 = 0.5 * (resid_white_sq_norm - log_det_X_V_inv_X)
    return term1 + term2 + term3
