<!-- profile=gemma4-26b-a4b-ck qid=2 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def ar1_profile(y, t, phi):
    n = len(y)
    if np.all(y == 0):
        return -np.inf
    q = np.power(phi, np.diff(t))
    term_sum = np.sum((y[1:] - q * y[:-1])**2 / (1 - q**2))
    S = y[0]**2 + term_sum
    return n * np.log(S / n) + np.sum(np.log(1 - q**2))
