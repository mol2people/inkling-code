<!-- profile=gpt-oss-120b-ck qid=5 ts=2026-12-16T15:01:00 -->
<!-- answer -->
import numpy as np

def se(X: np.ndarray, V: np.ndarray):
    """Standard errors of predictions for design matrix X and coefficient covariance V.
    Returns sqrt(max(0, variance_i)) for each observation without forming an n×n matrix.
    """
    # (X @ V) has shape (n, p)
    XV = X @ V
    # variance_i = sum_j XV[i, j] * X[i, j]
    var = np.einsum('ij,ij->i', XV, X)
    var = np.clip(var, 0.0, None)
    return np.sqrt(var)
