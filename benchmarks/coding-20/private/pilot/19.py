import numpy as np
def bands(point,a,b):
 p=np.asarray(point); d=np.asarray(a)-np.asarray(b); ok=np.isfinite(p); out=np.full((2,len(p)),np.nan)
 if not ok.any(): return out
 d=d[:,ok]; d=d[np.all(np.isfinite(d),axis=1)]
 if len(d)<2:return out
 sd=d.std(0,ddof=1); q=np.max(np.abs(d-p[ok])/sd,1); q=np.quantile(q,.95,method='linear');out[0,ok]=p[ok]-q*sd;out[1,ok]=p[ok]+q*sd;return out[0],out[1]
