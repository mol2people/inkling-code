<!-- profile=inkling-pi qid=14 wall=198.7s completion_tokens=10855 rounds=9 execs=8 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:29:22 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np, math

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    # no mutation; we only read
    n = P.shape[0]
    # assume aligned lengths; could validate? not needed maybe
    i = int(np.argmax(P))  # first max? np.argmax returns first occurrence? yes for equal maxima returns first? Need verify.
    if i == 0 or i == n-1:
        return periods[i]
    x0,x1,x2 = freqs[i-1], freqs[i], freqs[i+1]
    y0,y1,y2 = P[i-1], P[i], P[i+1]
    # fit y = a x^2 + b x + c
    # formula for a using slopes
    h0 = x1-x0
    h1 = x2-x1
    # slopes
    s01 = (y1-y0)/h0
    s12 = (y2-y1)/h1
    a = (s12-s01)/(x2-x0)  # since b/(2a)? let's verify: s12-s01 = a(x2+x1 - (x1+x0)) = a(x2-x0). yes.
    b = s01 - a*(x0+x1)  # since s01 = a(x1+x0)+b -> b=s01 - a(x0+x1)
    # alternative b = s12 - a*(x2+x1); same within fp? use average? hmm.
    vertex = -b/(2*a)
    if not np.isfinite(a) or a < 0: # spec nonnegative: a <= 0 return periods. (if a==0, b/(2a) nan)
        return periods[i]
    if not np.isfinite(vertex) or vertex < x0 or vertex > x2:
        return periods[i]
    return 1.0/vertex

print(np.argmax([1,3,3,2]))
# test with simple parabola
import numpy as np
x = np.arange(-10,11,dtype=float)
y = - (x-1.5)**2 + 5
P = y
periods = 1/np.maximum(x,1e-9) # irrelevant
freqs = x
print(peak_refine(P, periods, freqs))

1
1.0

>>> import numpy as np

def coef(x,y):
    # x array len3
    x0,x1,x2=x; y0,y1,y2=y
    h0=x1-x0; h1=x2-x1; L=x2-x0
    m01=(y1-y0)/h0
    m12=(y2-y1)/h1
    a=(m12-m01)/L
    b=m01-a*(x0+x1)
    c=y0-a*x0*x0-b*x0
    return a,b,c, -b/(2*a)

def coef_alt(x,y):
    # via numpy polynomial (least squares exact)
    p=np.polyfit(x,y,2)
    a,b,c=p
    return a,b,c,-b/(2*a)

for idx in range(1000):
    x0,x1,x2 = np.sort(np.random.randn(3))
    y = -0.5*(x - 0.3)**2 + 1.0 + np.random.rand() # sampled near parabola
    a,b,c,xv=coef([x0,x1,x2],y)
    a2,b2,c2,xv2=coef_alt([x0,x1,x2],y)
    assert np.allclose([a,b,c,xv],[a2,b2,c2,xv2], rtol=1e-10, atol=1e-12), (x0,x1,x2,y,[a,b,c,xv],[a2,b2,c2,xv2])
print('ok')

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 23, in <module>
  File "<repl>", line 5, in coef
ValueError: too many values to unpack (expected 3)

[error raised]
>>> import numpy as np

def coef(x,y):
    x0,x1,x2=x
    y0,y1,y2=y
    h0=x1-x0; h1=x2-x1; L=x2-x0
    m01=(y1-y0)/h0
    m12=(y2-y1)/h1
    a=(m12-m01)/L
    b=m01-a*(x0+x1)
    c=y0-a*x0*x0-b*x0
    return a,b,c,-b/(2*a)

def coef_alt(x,y):
    p=np.polyfit(x,y,2)
    a,b,c=p
    return a,b,c,-b/(2*a)

for idx in range(1000):
    xv = np.sort(np.random.randn(3))
    yv = -0.5*(xv - 0.3)**2 + 1.0 + np.random.rand()
    vals = coef(xv,yv)
    vals2 = coef_alt(xv,yv)
    assert np.allclose(vals, vals2, rtol=1e-8, atol=1e-10), (xv,yv,vals,vals2)
print('ok')

ok

>>> import numpy as np
rng=np.random.default_rng(0)
# check peak_refine vs reference implementation direct polynomial unweighted? compare
exec(open('/dev/stdin').read()) if False else None

(no output)
>>> import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.shape[0]
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]
    x0, x1, x2 = freqs[i-1], freqs[i], freqs[i+1]
    y0, y1, y2 = P[i-1], P[i], P[i+1]
    h0 = x1 - x0
    h1 = x2 - x1
    L = x2 - x0
    m01 = (y1 - y0) / h0
    m12 = (y2 - y1) / h1
    a = (m12 - m01) / L
    if not np.isfinite(a) or a >= 0:
        return periods[i]
    b = m01 - a * (x0 + x1)
    vertex = -b / (2.0 * a)
    if not np.isfinite(vertex) or vertex < x0 or vertex > x2:
        return periods[i]
    return 1.0 / vertex

# random reference using np.polyfit
for seed in range(1000):
    rng = np.random.default_rng(seed)
    n = 5
    x = np.sort(rng.standard_normal(n)).astype(float)
    # include huge/small maybe
    if seed % 3 == 0:
        x = np.sort(rng.uniform(-1e-3, 1e-3, n))
    ytrue = -0.5*(x-rng.standard_normal(1))**2 + 1.0 # shape?
    ytrue = -0.5*(x - np.random.default_rng(seed).standard_normal())**2 + 1.5
    # perturb
    y = ytrue + rng.standard_normal(n)*0.1
    periods = 1.0/np.maximum(x, 1e-3)
    ref = peak_refine(y, periods, x)
    # reference via polyfit
    i = int(np.argmax(y))
    if 0 < i < n-1:
        try:
            p = np.polyfit(x[i-1:i+2], y[i-1:i+2], 2)
            a = p[0]; b = p[1]
            if np.isfinite(a) and a < 0:
                v = -b/(2*a)
                if np.isfinite(v) and x[i-1] <= v <= x[i+1]:
                    ref = 1.0/v
        except Exception as e:
            raise
    print('ok', ref if False else '')
print('done')

ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
ok 
done

>>> import numpy as np

def vertex_direct(x0,x1,x2,y0,y1,y2):
    h0 = x1-x0; h1=x2-x1; L=x2-x0
    m01=(y1-y0)/h0; m12=(y2-y1)/h1
    a=(m12-m01)/L
    b=m01-a*(x0+x1)
    vertex=-b/(2*a)
    return a,b,vertex

bad=0
for seed in range(1000):
    rng=np.random.default_rng(seed)
    x=np.sort(rng.standard_normal(3))
    # choose vertex random within/near/outside to test
    v=rng.uniform(0.2*x[0], 1.5*x[-1]) if x[-1]!=x[0] else 0.0
    c=rng.standard_normal()
    y= -0.7*(x-v)**2 + c + rng.standard_normal(3)*1e-2
    a,b,vertex=vertex_direct(x[0],x[1],x[2],y[0],y[1],y[2])
    p=np.polyfit(x,y,2)
    if np.isfinite(a):
        if not np.allclose(a, p[0], rtol=1e-6, atol=1e-12): bad+=1
        if abs(p[0])>0:
            if not np.allclose(vertex, -p[1]/(2*p[0]), rtol=1e-6, atol=1e-10): bad+=1
print('bad', bad)

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 16, in <module>
  File "numpy/random/_generator.pyx", line 1102, in numpy.random._generator.Generator.uniform
  File "numpy/random/_common.pyx", line 639, in numpy.random._common.cont
ValueError: high - low < 0

[error raised]
>>> import numpy as np

def vertex_direct(x0,x1,x2,y0,y1,y2):
    h0 = x1-x0; h1=x2-x1; L=x2-x0
    m01=(y1-y0)/h0; m12=(y2-y1)/h1
    a=(m12-m01)/L
    b=m01-a*(x0+x1)
    vertex=-b/(2*a)
    return a,b,vertex

bad=0; n=0
for seed in range(5000):
    rng=np.random.default_rng(seed)
    x=np.sort(rng.standard_normal(3))
    v=rng.uniform(x[0]-1, x[-1]+1)
    c=rng.standard_normal()
    y= -0.7*(x-v)**2 + c + rng.standard_normal(3)*1e-3
    a,b,vertex=vertex_direct(*x,*y)
    p=np.polyfit(x,y,2)
    n+=1
    if not np.allclose(a, p[0], rtol=1e-7, atol=1e-10):
        bad+=1
        print('a', a,p[0], seed)
    if abs(p[0])>0:
        ref=-p[1]/(2*p[0])
        if not np.allclose(vertex, ref, rtol=1e-7, atol=1e-8):
            bad+=1
            print('v', vertex, ref, seed)
print('bad', bad, 'n', n)

bad 0 n 5000

>>> import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.shape[0]
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]
    x0, x1, x2 = freqs[i-1], freqs[i], freqs[i+1]
    y0, y1, y2 = P[i-1], P[i], P[i+1]
    h0 = x1 - x0
    h1 = x2 - x1
    L = x2 - x0
    m01 = (y1 - y0) / h0
    m12 = (y2 - y1) / h1
    a = (m12 - m01) / L
    if not np.isfinite(a) or a >= 0:
        return periods[i]
    b = m01 - a * (x0 + x1)
    vertex = -b / (2.0 * a)
    if not np.isfinite(vertex) or vertex < x0 or vertex > x2:
        return periods[i]
    return 1.0 / vertex

# boundary/equal maxima
P=np.array([5,3,3]); freqs=np.array([1.,2.,3.]); periods=np.array([10.,20.,30.])
print(peak_refine(P,periods,freqs)) # i=0 (first max) => periods[0]
P=np.array([5,5,5]); freqs=np.array([1.,2.,3.]); periods=np.array([10.,20.,30.])
print(peak_refine(P,periods,freqs)) # i=0
P=np.array([3,5,4]); freqs=np.array([1.,2.,3.]); periods=np.array([10.,20.,30.])
print(peak_refine(P,periods,freqs)) # i=1 (middle), parabola through (1,3),(2,5),(3,4): a?
# parabola through points, compute center
P=np.array([3,5,9]) # ascending not peak
print(peak_refine(P,periods,freqs)) # i=2 last -> periods[2]

10.0
10.0
0.46153846153846156
30.0

```
<!-- answer -->
import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    n = P.shape[0]
    maxv = np.max(P)
    i = int(np.nonzero(P == maxv)[0][0])  # first index attaining the maximum

    if i == 0 or i == n - 1:
        return periods[i]

    x0, x1, x2 = freqs[i - 1], freqs[i], freqs[i + 1]
    y0, y1, y2 = P[i - 1], P[i], P[i + 1]

    h0 = x1 - x0
    h1 = x2 - x1
    m01 = (y1 - y0) / h0
    m12 = (y2 - y1) / h1
    a = (m12 - m01) / (x2 - x0)

    if not np.isfinite(a) or a >= 0:
        return periods[i]

    b = m01 - a * (x0 + x1)
    vertex = -b / (2.0 * a)

    if not np.isfinite(vertex) or vertex < x0 or vertex > x2:
        return periods[i]

    return 1.0 / vertex
