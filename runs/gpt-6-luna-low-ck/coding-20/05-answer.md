<!-- profile=gpt-6-luna-low-ck qid=5 ts=2026-12-15T13:27:52+01:00 -->
<!-- answer -->
import numpy as np

def se(X, V):
    variances = np.einsum('ij,jk,ik->i', X, V, X)
    return np.sqrt(np.maximum(variances, 0.0))
