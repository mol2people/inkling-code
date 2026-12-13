import numpy as np
def reml(y,X,A,D,s):
 V=np.exp(s)*A+D; C=np.linalg.cholesky(V); yw=np.linalg.solve(C,y); Xw=np.linalg.solve(C,X); Q,R=np.linalg.qr(Xw,mode='reduced'); e=yw-Q@(Q.T@yw); n,p=X.shape; return .5*((n-p)*np.log(2*np.pi)+2*np.sum(np.log(np.diag(C)))+2*np.sum(np.log(np.abs(np.diag(R))))+e@e)
