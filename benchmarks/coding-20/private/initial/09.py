import numpy as np
def power(beta,G,rss):
    q=beta.reshape(beta.shape[:-1]+(-1,2)); v=np.einsum('...ki,kij,...kj->...k',q,G,q); r=np.asarray(rss); z=v/r[...,None]; return np.clip(z,0,1)
