import numpy as np
def bands(point,a,b):
    m=len(point); d=a-b; keep=np.isfinite(point)&(np.sum(np.isfinite(d),axis=0)>=2); lo=up=np.full(m,np.nan)
    if not keep.any(): return lo,up
    z=np.all(np.isfinite(d[:,keep]),axis=1)
    if z.sum()<2:return lo,up
    D=d[z][:,keep]; sd=D.std(0,ddof=1); q=np.mean(D,0); r=np.max(np.abs(D-point[keep])/np.where(sd>0,sd,1),1); mult=np.quantile(r,.95,method='linear'); lo[keep]=point[keep]-mult*sd;up[keep]=point[keep]+mult*sd;lo[keep][sd==0]=point[keep][sd==0];up[keep][sd==0]=point[keep][sd==0];return lo,up
