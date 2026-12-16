<!-- profile=gemma4-26b-a4b-ck qid=12 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def spectrum(t, Q, L, f, Y):
    n = len(t)
    r = Q.shape[1]
    B = Y.shape[0]
    nf = len(f)
    
    def solve_lower(L_mat, b_vec):
        size = L_mat.shape[0]
        x = np.zeros_like(b_vec, dtype=float)
        for i in range(size):
            s = 0.0
            for j in range(i):
                s += L_mat[i, j] * x[j]
            x[i] = (b_vec[i] - s) / L_mat[i, i]
        return x

    res = np.zeros((B, nf))
    t_rel = t - t[0]
    
    for b in range(B):
        q_b = Q.T @ Y[b, :]
        x_b = solve_lower(L, q_b)
        Z_b = Q @ x_b
        
        z_norm_sq = np.sum(Z_b**2)
        if z_norm_sq == 0:
            continue
            
        for i in range(nf):
            f_val = f[i]
            cos_f = np.cos(2 * np.pi * f_val * t_rel)
            sin_f = np.sin(2 * np.pi * f_val * t_rel)
            X_f = np.column_stack([cos_f, sin_f])
            
            U, S, Vh = np.linalg.svd(X_f, full_matrices=False)
            
            max_s = S[0]
            rank = 0
            if max_s > 1e-10:
                if len(S) > 1 and S[1] > 1e-10 * max_s:
                    rank = 2
                else:
                    rank = 1
            
            if rank > 0:
                U_r = U[:, :rank]
                proj_coeffs = U_r.T @ Z_b
                e_exp = np.sum(proj_coeffs**2)
                res[b, i] = e_exp / z_norm_sq

    return res
