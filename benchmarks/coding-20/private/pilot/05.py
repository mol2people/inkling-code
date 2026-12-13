import numpy as np
def se(X,V): return np.sqrt(np.maximum(np.einsum('ij,jk,ik->i',X,V,X),0))
