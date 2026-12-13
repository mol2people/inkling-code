import numpy as np
def score(y,X,A,D,s):
    V=np.exp(s)*A+D; C=np.linalg.cholesky(V); W=np.linalg.solve(C,X); z=np.linalg.solve(C,y); R=np.linalg.cholesky(W.T@W); bh=np.linalg.solve(R.T,np.linalg.solve(R,W.T@z)); e=z-W@bh; n,p=X.shape; ld=2*np.log(np.diag(C)).sum(); ldr=2*np.log(np.diag(R)).sum(); q=e@e; Vs=np.exp(s)*A; tr=np.trace(np.linalg.solve(C,np.linalg.solve(C.T,Vs))); U=np.linalg.solve(C,W); H=np.linalg.solve(R,U.T); tr-=np.sum(H*H); de=-(e@np.linalg.solve(C.T,np.linalg.solve(C,Vs@np.linalg.solve(C.T,e))))
    return .5*(ld+ldr+q+(n-p)*np.log(2*np.pi)),.5*(tr+de)
