import numpy as np
def power(beta,G,rss):
 b=np.asarray(beta); k=b.shape[-1]//2; pairs=b.reshape(b.shape[:-1]+(k,2)); q=np.einsum('...ki,...kij,...kj->...k',pairs,G,pairs); return np.clip(q/np.asarray(rss)[...,None],0,1)
