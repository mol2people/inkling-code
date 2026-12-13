import numpy as np
def spectrum(t,Q,L,f,Y):
 t=np.asarray(t); z=np.linalg.solve(L,Q.T@np.asarray(Y).T); out=np.zeros((Y.shape[0],len(f))); u=t-t[0]
 for j,ff in enumerate(f):
  H=np.vstack((np.cos(2*np.pi*ff*u),np.sin(2*np.pi*ff*u))).T; w=np.linalg.lstsq(H,np.linalg.solve(L,Q.T@np.vstack((np.cos(2*np.pi*ff*u),np.sin(2*np.pi*ff*u)))),rcond=None)[0] if Q.shape[1] else np.zeros((2,2))
  for i in range(Y.shape[0]):
   c=np.linalg.lstsq(H,z[:,i],rcond=None)[0]; out[i,j]=np.sum((H@c)**2)/np.sum(z[:,i]**2) if np.sum(z[:,i]**2)>0 else 0
 return out
