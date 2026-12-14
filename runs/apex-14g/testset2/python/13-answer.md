<!-- profile=inkling-pi qid=13 wall=256.9s completion_tokens=12905 rounds=6 execs=5 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:26:03 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
freqs = np.array([0., 0.5, 1.0, 1.5, 2.0])
P_obs = np.array([1, 3, 2, 5, 1])
mask = (freqs >= -1e-12) & (freqs <= 1.5 + 1e-12)
np.trapz(P_obs[mask], x=freqs[mask]), freqs[mask]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 39, in run
    v = eval(compile(ast.Expression(last.value),
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repl>", line 5, in <module>
  File "/Users/bulat/Documents/inkling-code/.micromamba/env/lib/python3.12/site-packages/numpy/__init__.py", line 769, in __getattr__
    raise AttributeError(f"module {__name__!r} has no attribute {attr!r}")
AttributeError: module 'numpy' has no attribute 'trapz'. Did you mean: 'trace'?

[error raised]
>>> import numpy as np
print(hasattr(np, 'trapezoid'), hasattr(np, 'trapz'), np.__version__)
freqs = np.array([0., 0.5, 1.0, 1.5, 2.0])
P_obs = np.array([1, 3, 2, 5, 1])
q = np.trapezoid(P_obs[(freqs >= -1e-12) & (freqs <= 1.5 + 1e-12)], x=freqs[(freqs >= -1e-12) & (freqs <= 1.5 + 1e-12)])/2.0
q
True False 2.5.5
np.float64(2.0)

>>> import numpy as np

def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    try:
        trap = np.trapezoid
    except AttributeError:
        trap = np.trapz
    band = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(band) < 2:
        return np.nan, np.nan, np.nan
    x = freqs[band]
    if P_obs.ndim == 1:
        q_vals = trap(P_obs[band], x=x) / delta_f
    else:
        q_vals = trap(P_obs[:, band], x=x, axis=-1) / delta_f
    q = float(np.asarray(q_vals).reshape(-1)[0]) if np.asarray(q_vals).size == 1 else q_vals
    data = P_null[:, band]
    finite = np.isfinite(data).all(axis=1)
    kept = data[finite]
    b = int(np.count_nonzero(finite))
    if b < 2:
        return q, np.nan, np.nan
    rep = trap(kept, x=x, axis=-1) / delta_f
    se = np.std(rep, ddof=1) / np.sqrt(b)
    p = (1.0 + np.count_nonzero(rep >= q)) / (b + 1)
    return q, se, p

freqs = np.array([0.0, 0.5, 1.0, 2.0, 3.0])
P_obs = np.array([1., 3., 2., 5., 1.])
P_null = np.array([[1., 3., 2., 5., 1.], [1., np.nan, 2., 5., 1.], [0.5, 2.5, 2., 4., 0.5], [1.5, np.inf, 2., 5., 1.]])
print(q_band(P_obs, P_null, freqs, 0.0, 2.0, 2.0))
print(np.trapezoid(P_null[0,[0,1,2,3]], x=freqs[[0,1,2,3]])/2.0)
(2.875, np.float64(0.21874999999999997), np.float64(0.6666666666666666))
2.875

>>> def q_band2(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    band = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(band) < 2: return np.nan, np.nan, np.nan
    x = freqs[band]
    q = np.trapezoid(P_obs[:, band] if P_obs.ndim == 2 else P_obs[band], x=x, axis=-1) / delta_f
    q = float(np.asarray(q).reshape(-1)[0]) if np.asarray(q).size == 1 else q
    data = P_null[:, band]
    finite = np.isfinite(data).all(axis=1)
    if finite.sum() < 2: return q, np.nan, np.nan
    rep = np.trapezoid(data[finite], x=x, axis=-1) / delta_f
    b = int(finite.sum())
    se = np.std(rep, ddof=1) / np.sqrt(b)
    p = (1.0 + np.count_nonzero(rep >= q)) / (b + 1)
    return q, se, p
print(q_band2(np.array([[1.,3.,2.,5.]]), np.array([[1.,3.,2.,5.],[2.,3.,2.,5.]]), freqs, 0,2,2))
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 39, in run
    v = eval(compile(ast.Expression(last.value),
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repl>", line 18, in <module>
  File "<repl>", line 8, in q_band2
IndexError: boolean index did not match indexed array along axis 1; size of axis is 4 but size of corresponding boolean axis is 5

[error raised]
>>> fr = np.array([0.0, 0.5, 1.0, 2.0])
print(q_band2(np.array([[1.,3.,2.,5.]]), np.array([[1.,3.,2.,5.],[2.,3.,2.,5.],[np.nan,1,2,5]]), fr, 0.0, 2.0, 2.0))
(2.875, np.float64(0.0625), np.float64(1.0))

```
<!-- answer -->
import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    band = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if int(band.sum()) < 2:
        return np.nan, np.nan, np.nan

    x = freqs[band]
    try:
        trapezoid = np.trapezoid
    except AttributeError:
        trapezoid = np.trapz

    if P_obs.ndim == 1:
        q = float(trapezoid(P_obs[band], x=x) / delta_f)
    else:
        q_vals = trapezoid(P_obs[:, band], x=x, axis=-1) / delta_f
        q = float(q_vals.reshape(-1)[0]) if q_vals.size == 1 else q_vals

    kept_data = P_null[:, band]
    finite = np.isfinite(kept_data).all(axis=1)
    b = int(finite.sum())
    if b < 2:
        return q, np.nan, np.nan

    rep = trapezoid(kept_data[finite], x=x, axis=-1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.count_nonzero(rep >= q)) / (b + 1))
    return q, se, p