<!-- profile=inkling-pi qid=9 wall=203.6s completion_tokens=11943 rounds=7 execs=6 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:11:27 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
import math

def rts_smooth(y, t, var, phi, noise):
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t, dtype=float).reshape(-1)
    n = y.size
    logphi = math.log(phi)

    m_filt = np.zeros(n)
    P_filt = np.zeros(n)
    m_pred = np.zeros(n)
    P_pred = np.zeros(n)

    q = np.ones(n)
    for k in range(1, n):
        q[k] = math.exp((t[k] - t[k-1]) * logphi)

    m_pred[0] = 0.0
    P_pred[0] = var
    for k in range(n):
        K = P_pred[k] / (P_pred[k] + noise)
        m_f = m_pred[k] + K * (y[k] - m_pred[k])
        P = (1.0 - K) * (1.0 - K) * P_pred[k] + K * K * noise
        m_filt[k] = m_f
        P_filt[k] = P
        if k + 1 < n:
            m_pred[k+1] = q[k+1] * m_filt[k]
            P_pred[k+1] = q[k+1] * q[k+1] * P_filt[k] + var * (1.0 - q[k+1] * q[k+1])

    m_s = m_filt.copy()
    P_s = P_filt.copy()
    for k in range(n - 2, -1, -1):
        J = P_filt[k] * q[k+1] / P_pred[k+1]
        m_s[k] = m_filt[k] + J * (m_s[k+1] - m_pred[k+1])
        P_s[k] = P_filt[k] + J * (P_s[k+1] - P_pred[k+1]) * J
    P_s = np.maximum(P_s, 0.0)
    return m_s, P_s

print("implementation loaded")
implementation loaded

>>> def bruteforce(y, t, var, phi, noise):
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t, dtype=float).reshape(-1)
    n = y.size
    logphi = math.log(phi)
    S = np.zeros((n, n))
    S[0,0] = var
    # propagate covariance properly:
    for k in range(1, n):
        q = math.exp((t[k]-t[k-1])*logphi)
        S[k, k] = q*q*S[k-1, k-1] + var*(1 - q*q)
        # cross Cov(x_i, x_k) = q * Cov(x_i, x_{k-1}) ? x_k = q x_{k-1}+e; Cov(x_i,x_k)=q*Cov(x_i,x_{k-1})
        for i in range(k):
            S[i, k] = q * S[i, k-1]
    S = S + 0  # symmetric by construction? S[k,i] not symmetric above; fix:
    S = (S + S.T) / 2
    C = S + np.eye(n) * noise
    Cinverse_y = np.linalg.solve(C, y)
    m = S @ Cinverse_y
    P = S - S @ np.linalg.solve(C, S.T)
    return m, np.maximum(np.diag(P), 0.0)

def relerr(a, b):
    return np.max(np.abs(a-b) / np.maximum(np.abs(b), 1e-300))

rng = np.random.default_rng(0)
for trial in range(5):
    n = rng.integers(1, 8)
    t = np.sort(rng.uniform(0, 5, n))
    t = np.unique(t)
    # need strictly increasing; keep sorted unique
    var = 10 ** rng.uniform(-12, 0)
    noise = 10 ** rng.uniform(-12, 0)
    phi = 1 - 10 ** rng.uniform(-13, -1)
    y = rng.normal(0, 1, t.size)
    m_r, p_r = rts_smooth(y, t, var, phi, noise)
    m_b, p_b = bruteforce(y, t, var, phi, noise)
    print("trial", trial, "n", t.size, "mean err", relerr(m_r, m_b), "var err", relerr(p_r, p_b))
trial 0 n 6 mean err 11.921322544605287 var err 0.41459889940736916
trial 1 n 5 mean err 9.140684084847052 var err 8.337200173802054e-07
trial 2 n 7 mean err 4.831414702514084 var err 0.4846964220501666
trial 3 n 5 mean err 0.19751156097347858 var err 0.24082252781585892
trial 4 n 4 mean err 0.004063919698409034 var err 0.00019848057606387324

>>> rng = np.random.default_rng(1)
n = 3
t = np.array([0.0, 1.0, 2.5])
var = 1.0
noise = 0.5
phi = 0.9
y = np.array([0.3, -0.2, 0.8])
m_r, p_r = rts_smooth(y, t, var, phi, noise)
m_b, p_b = bruteforce(y, t, var, phi, noise)
print("rts", m_r, p_r)
print("brute", m_b, p_b)
logphi = math.log(phi)
S = np.zeros((3,3))
S[0,0]=1.0
for k in range(1,3):
    q=math.exp((t[k]-t[k-1])*logphi)
    S[k,k]=q*q*S[k-1,k-1]+1.0*(1-q*q)
    for i in range(k):
        S[i,k]=q*S[i,k-1]
S=(S+S.T)/2
print(S)
C=S+np.eye(3)*noise
print(np.linalg.solve(C,y))
print("m brute", S@np.linalg.solve(C,y))
rts [0.19436105 0.17135362 0.37607282] [0.2207627  0.19533393 0.23563332]
brute [ 0.22380013 -0.02604318  0.50334253] [0.31023297 0.30705504 0.3120914 ]
[[1.         0.45       0.38421674]
 [0.45       1.         0.42690748]
 [0.38421674 0.42690748 1.        ]]
[ 0.15239974 -0.34791365  0.59331494]
m brute [ 0.22380013 -0.02604318  0.50334253]

>>> phi=0.9; var=1.0; noise=0.5
y=np.array([0.3,-0.2,0.8]); t=np.array([0,1,2.5])
logphi=math.log(phi)
q=np.array([1.0, math.exp((t[1]-t[0])*logphi), math.exp((t[2]-t[1])*logphi)])
print(q)
# step by step
P=var; m_f=0.0
for k in range(3):
    if k==0: pred_m=0.0; pred_P=var
    else:
        pred_m=q[k]*m_f
        pred_P=q[k]**2*P+var*(1-q[k]**2)
    S_=pred_P+noise
    K=pred_P/S_
    m_f=pred_m+K*(y[k]-pred_m)
    P=(1-K)**2*pred_P+K**2*noise
    print(k, "pred", pred_m, pred_P, "K", K, "filt", m_f, P)
[1.         0.9        0.85381497]
0 pred 0.0 1.0 K 0.6666666666666666 filt 0.19999999999999998 0.33333333333333337
1 pred 0.18 0.46 K 0.4791666666666667 filt -0.0020833333333333537 0.23958333333333331
2 pred -0.0017787811838447308 0.44565625 K 0.4712666468391659 filt 0.3760728165314592 0.23563332341958293

>>> def bruteforce(y, t, var, phi, noise):
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t, dtype=float).reshape(-1)
    n = y.size
    logphi = math.log(phi)
    S = np.zeros((n, n))
    S[0,0] = var
    for k in range(1, n):
        q = math.exp((t[k]-t[k-1])*logphi)
        S[k,k] = q*q*S[k-1,k-1] + var*(1 - q*q)
        for i in range(k):
            c = q * S[i,k-1]
            S[i,k] = c
            S[k,i] = c
    C = S + np.eye(n)*noise
    m = S @ np.linalg.solve(C, y)
    # build full posterior covariance properly
    P = S - S @ np.linalg.solve(C, S)
    return m, np.maximum(np.diag(P), 0.0)

for trial in range(5):
    rng = np.random.default_rng(trial)
    n = rng.integers(1, 8)
    t = np.sort(rng.uniform(0, 5, n))
    t = np.unique(t)
    var = 10 ** rng.uniform(-12, 0)
    noise = 10 ** rng.uniform(-12, 0)
    phi = 1 - 10 ** rng.uniform(-13, -1)
    y = rng.normal(0, 1, t.size)
    m_r, p_r = rts_smooth(y, t, var, phi, noise)
    m_b, p_b = bruteforce(y, t, var, phi, noise)
    print("n", t.size, "mean err", relerr(m_r, m_b), "var err", relerr(p_r, p_b))
n 6 mean err 1.5415646267714148e-14 var err 6.426283766196785e-14
n 4 mean err 1.9554177282024607e-16 var err 0.0
n 6 mean err 6.928836795161198e-15 var err 1.7844256054836244e-16
n 6 mean err 1.6598625035127347e-16 var err 1.5651419316718928e-16
n 6 mean err 6.774420966639609e-16 var err 4.160510110530052e-16

>>> extremes = [
    (np.array([3.0]), np.array([0.0]), 1e-12, 1.0 - 1e-13, 1e-12),
    (np.array([0.1,0.2,0.3]), np.array([0.0, 0.5, 2.0]), 1e-12, 1.0 - 1e-13, 1e-12),
    (np.array([0.0, 100.0, 200.0, 300.0]), np.array([0.0, 1.0, 2.0, 3.0]), 1e-12, 1.0 - 1e-13, 1e-12),
    (np.array([1e6, -1e6, 5.0]), np.array([0.0, 1.0, 2.0]), 1e-12, math.exp(-1e-13), 1e-12),
]
for y, t, var, phi, noise in extremes:
    m_r, p_r = rts_smooth(y, t, var, phi, noise)
    m_b, p_b = bruteforce(y, t, var, phi, noise)
    print("mean err", relerr(m_r, m_b), "var err", relerr(p_r, p_b), "n", len(t))
    print("var out", p_r, "brute", p_b)
mean err 0.0 var err 0.0 n 1
var out [5.e-13] brute [5.e-13]
mean err 3.700743415417682e-16 var err 2.01948391736478e-16 n 3
var out [2.5e-13 2.5e-13 2.5e-13] brute [2.5e-13 2.5e-13 2.5e-13]
mean err 4.736951571732266e-16 var err 8.835242138468269e-16 n 4
var out [2.e-13 2.e-13 2.e-13 2.e-13] brute [2.e-13 2.e-13 2.e-13 2.e-13]
mean err 1.0469011276436709e-10 var err 2.0194839173649824e-16 n 3
var out [2.5e-13 2.5e-13 2.5e-13] brute [2.5e-13 2.5e-13 2.5e-13]

```
<!-- answer -->
import math
import numpy as np


def rts_smooth(y, t, var, phi, noise):
    # y: (n,) observations; t: (n,) strictly increasing times (days)
    # var: initial x_0 variance; phi in (0,1); noise: observation variance
    y = np.asarray(y, dtype=float).reshape(-1)
    t = np.asarray(t, dtype=float).reshape(-1)
    n = y.size
    logphi = math.log(phi)

    # q[k] = phi^(t[k]-t[k-1]) for k>=1; q[0] unused
    q = np.ones(n)
    for k in range(1, n):
        q[k] = math.exp((t[k] - t[k - 1]) * logphi)

    m_filt = np.zeros(n)
    P_filt = np.zeros(n)
    m_pred = np.zeros(n)
    P_pred = np.zeros(n)
    m_pred[0] = 0.0
    P_pred[0] = var

    # Kalman filter; Joseph-form covariance update
    for k in range(n):
        K = P_pred[k] / (P_pred[k] + noise)
        m_f = m_pred[k] + K * (y[k] - m_pred[k])
        P_f = (1.0 - K) * (1.0 - K) * P_pred[k] + K * K * noise
        m_filt[k] = m_f
        P_filt[k] = P_f
        if k + 1 < n:
            q_next = q[k + 1]
            m_pred[k + 1] = q_next * m_filt[k]
            P_pred[k + 1] = q_next * q_next * P_filt[k] + var * (1.0 - q_next * q_next)

    # Rauch-Tung-Striebel smoother (backward pass)
    m_s = m_filt.copy()
    P_s = P_filt.copy()
    for k in range(n - 2, -1, -1):
        J = P_filt[k] * q[k + 1] / P_pred[k + 1]
        m_s[k] = m_filt[k] + J * (m_s[k + 1] - m_pred[k + 1])
        P_s[k] = P_filt[k] + J * (P_s[k + 1] - P_pred[k + 1]) * J

    P_s = np.maximum(P_s, 0.0)
    return m_s, P_s
