"""One-off numerical checks. Run from this directory on trusted submissions only."""
import ctypes as c
from pathlib import Path
import runpy, subprocess, tempfile
import numpy as np
from numpy.testing import assert_allclose as eq
from decimal import Decimal as Dec, localcontext

rng=np.random.default_rng(42)
def py(i,name):
    return runpy.run_path(f'pilot/{i:02}.py')[name]

def native(i,name,types):
    with tempfile.TemporaryDirectory() as d:
        path=d+'/f.so'
        subprocess.run(['cc','-std=c11','-shared','-fPIC',f'pilot/{i:02}.c','-lm','-o',path],check=True)
        f=getattr(c.CDLL(path),name)
        f.restype=None if i==3 else c.c_double
        f.argtypes=[dict(i=c.c_int,d=c.c_double,I=c.POINTER(c.c_int),D=c.POINTER(c.c_double))[t] for t in types]
        return f

def I(x):return (c.c_int*len(x))(*x)
def D(x):return (c.c_double*len(x))(*x)
p=np.nextafter(1.,0.)
def test(i):
    if i==1:
        f=py(i,'ages')
        for d,w in [(-32,(18,19,18)),(-31,(19,19,18)),(-1,(19,19,19)),(0,(19,20,19))]:assert f(d,1950)==w
    if i==3:
        f=native(i,'blocks','IiiI')
        for x in [[],[-4,-3,26,27,146,147,176,177]]:
            out=I([-1]*6); f(I(x),len(x),-3,out)
            eq(out,[sum(s<=d<s+30 for d in x) for s in range(-3,177,30)])
    if i==5:
        X=rng.normal(size=(8,3)); A=rng.normal(size=(3,3)); V=A@A.T
        f=py(i,'se'); eq(f(X,V),np.sqrt(np.diag(X@V@X.T))); eq(f(X,-V),np.zeros(8))
    if i==7:
        f=native(i,'kkt','DDid')
        assert f(D([0]),D([np.nan]),1,2)==np.inf
        eq(f(D([-2+5e-10,2,0]),D([9,-6,-2]),3,2),2)
    if i==9:
        f=py(i,'power')
        for shape in [(),(2,),(3,2)]:
            x=rng.normal(size=shape+(8,))[...,::2]; G=np.array([[[1,.2],[.2,2]],np.eye(2)])
            r=rng.uniform(1,9,size=shape)
            ref=np.stack([((v@a)*v).sum(-1)/r for v,a in zip(np.split(x,2,-1),G)],-1)
            eq(f(x,G,r),ref.clip(0,1))
    if i==10:
        f=native(i,'innovation','ddi')
        for v,r,g in [(1,0,0),(2,0,3),(1e300,p,10**9),(1,p,1),(5e-324,p,1)]:
            with localcontext() as ctx:
                ctx.prec=70
                ans=float((Dec(v)*(1-Dec(float(r))**(2*g))).sqrt()) if g else 0
            eq(f(v,r,g),ans,rtol=1e-12,atol=0)
    if i==12:
        f=py(i,'spectrum'); t=np.arange(8.)+51
        for Q in [np.linalg.qr(rng.normal(size=(8,5)))[0],np.eye(8)[:,1:]]:
            L=np.tril(rng.normal(size=(Q.shape[1],)*2))*.2+np.eye(Q.shape[1])
            Y=rng.normal(size=(4,8));Y[0]=0
            freqs=np.array([0,.13,.5]);Z=np.linalg.solve(L,Q.T@Y.T); ref=[]
            for h in freqs:
                a=(t-t[0])*2*np.pi*h; C=np.linalg.solve(L,Q.T@np.stack([np.cos(a),np.sin(a)],1))
                pred=C@np.linalg.pinv(C,rcond=1e-10)@Z
                ref.append((pred**2).sum(0)/np.maximum((Z**2).sum(0),1e-100))
            eq(f(t,Q,L,freqs,Y),np.array(ref).T,atol=1e-10)
    if i==14:
        f=native(i,'profile','IDid')
        for y,r in [([0.,0.],0.),([1e-200],.5),([1e200,-1e200,0],.99),([2.,-3.,5.],.6)]:
            n=len(y); t=[0,3,7][:n]; m=max(map(abs,y))
            if not m:assert f(I(t),D(y),n,r)==-np.inf;continue
            u=np.array(y)/m; h=r**np.diff(t);v=-np.expm1(2*np.diff(t)*np.log(r))
            ref=n*np.log(m)+.5*(n*np.log((u[0]**2+sum((u[1:]-h*u[:-1])**2/v))/n)+np.log(v).sum())
            eq(f(I(t),D(y),n,r),ref,atol=1e-8)
    if i==15:
        f=py(i,'reml');X=rng.normal(size=(8,3)); y=rng.normal(size=8)
        A,D0=[u@u.T+np.eye(8) for u in rng.normal(size=(2,8,8))]
        def obj(s):
            V=np.exp(s)*A+D0;W=np.linalg.inv(V); H=X.T@W@X
            e=y-X@np.linalg.solve(H,X.T@W@y)
            return .5*(5*np.log(2*np.pi)+np.linalg.slogdet(V)[1]+np.linalg.slogdet(H)[1]+e@W@e)
        for s in [-1.,.4]:
            eq(f(y,X,A,D0,s),obj(s),atol=1e-8)
    if i==18:
        f=native(i,'nll','IDiddddd')
        for t in [[],[1],[1,1,1,3,8,100]]:
            y=rng.normal(size=len(t));dt=np.abs(np.subtract.outer(t,t))
            V=2.*0.**dt+3*.94**dt+.1*np.eye(len(t))
            eq(f(I(t),D(y),len(t),2,0,3,.94,.1),.5*(len(t)*np.log(2*np.pi)+np.linalg.slogdet(V)[1]+y@np.linalg.solve(V,y)),atol=1e-9)
    if i==19:
        f=py(i,'bands')
        a=np.array([[1.,2.,np.nan],[2.,7.,np.nan],[3.,6.,5.],[10.,np.nan,np.nan]])
        z=np.array([2.,4.,np.nan]);s=a[:3,:2].std(0,ddof=1);q=np.quantile([max(1,2/s[1]),3/s[1],max(1,2/s[1])],.95)
        w=np.r_[q*s,np.nan];eq(f(z,a,np.zeros_like(a)),(z-w,z+w),atol=1e-10)
        eq(f(z,a[2:],np.zeros_like(a[2:])),np.full((2,3),np.nan))
    if i==20:
        f=native(i,'energy','IDid')
        for r in [0.,.9,1.,p]:
            t=[-1,-1,3,8];v=np.array([1.,2.,-4.,7.]);eq(f(I(t),D(v),4,r),v@(r**np.abs(np.subtract.outer(t,t)))@v)
        eq(f(I([1,2]),D([1e8,-1e8]),2,p),2e16*(1-p),rtol=1e-10)
for i in [1,3,5,7,9,10,12,14,15,18,19,20]:
    try:test(i)
    except Exception as e: print(i,'FAIL',repr(e))
    else:print(i,'PASS')
