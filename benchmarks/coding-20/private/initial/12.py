import numpy as np
def spectrum(t,Q,L,f,Y):
    Z=np.linalg.solve(L,Q.T@Y.T); u=t-t[0]; out=np.zeros((Y.shape[0],len(f)))
    for j,w in enumerate(f):
        H=np.column_stack((np.cos(2*np.pi*w*u),np.sin(2*np.pi*w*u))); T=np.linalg.solve(L,Q.T@H); U,s,V=np.linalg.svd(T,full_matrices=False); keep=s>1e-10*s[0] if s.size else s; P=(V[keep].T/s[keep])@U[:,keep].T if s.size else np.zeros((2,Z.shape[0])); fit=P@Z; den=np.sum(Z*Z,axis=0); out[:,j]=np.where(den>0,np.sum(fit*fit,axis=0)/den,0)
    return out.T
