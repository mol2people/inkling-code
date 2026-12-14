<!-- profile=inkling-pi qid=10 wall=304.2s completion_tokens=14325 rounds=9 execs=8 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:16:31 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def circular_block_draws(e, dates, block, starts):
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)
    pos = dates - dates[0]
    span = int(dates[-1] - dates[0] + 1)
    n = e.shape[0]
    out = np.empty((starts.shape[0], n), dtype=np.float64)
    for r in range(starts.shape[0]):
        parts = []
        for s in starts[r]:
            rel = (pos - int(s)) % span
            idx = np.nonzero(rel < block)[0]
            if idx.size:
                order = np.argsort(rel[idx], kind='stable')
                parts.append(e[idx[order]])
        row = np.concatenate(parts) if parts else np.empty(0, dtype=np.float64)
        if row.size < n:
            raise ValueError('row concatenation shorter than output length')
        out[r] = row[:n]
    return out

dates = np.arange(5, 15, dtype=np.int64)  # 5..14
e = np.arange(5, 15, dtype=np.float64)
starts = np.array([[8, 0], [3]])  # offsets? (positions) e.g. rel with pos 0..9; choose as offsets
print(circular_block_draws(e, dates, 3, starts))
print('expected row0:', [e[i] for i in np.argsort(((np.arange(10)-8)%10)[:3], kind='stable') for i in np.nonzero(((np.arange(10)-8)%10)<3)[0]])

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 27, in <module>
ValueError: setting an array element with a sequence. The requested array has an inhomogeneous shape after 1 dimensions. The detected shape was (2,) + inhomogeneous part.

[error raised]
>>> dates = np.arange(5, 15, dtype=np.int64)
e = np.arange(5, 15, dtype=np.float64)
starts = np.array([[8, 0], [3]])
print(circular_block_draws(e, dates, 3, starts))

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 3, in <module>
ValueError: setting an array element with a sequence. The requested array has an inhomogeneous shape after 1 dimensions. The detected shape was (2,) + inhomogeneous part.

[error raised]
>>> dates = np.array([0,2,5,7,9,11], dtype=np.int64)
e = np.arange(6, dtype=np.float64)
starts = np.array([[8,0],[3,1]], dtype=np.int64)
print(circular_block_draws(e, dates, 3, starts))
print('expected row0 rel for s=8:', sorted([((pos-8)%12, pos, e[i]) for i,pos in enumerate(dates)], key=lambda x:x[0])[:3])

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 4, in <module>
  File "<repl>", line 21, in circular_block_draws
ValueError: row concatenation shorter than output length

[error raised]
>>> dates = np.arange(6, dtype=np.int64)  # 0..5
e = np.arange(6, dtype=np.float64)
starts = np.array([[5, 2], [0]], dtype=np.int64)
print(circular_block_draws(e, dates, 3, starts))
print('rel start=5', ((np.arange(6)-5)%6)[:6])
print('rel start=2', ((np.arange(6)-2)%6)[:6])

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 3, in <module>
ValueError: setting an array element with a sequence. The requested array has an inhomogeneous shape after 1 dimensions. The detected shape was (2,) + inhomogeneous part.

[error raised]
>>> dates = np.arange(6, dtype=np.int64)
e = np.arange(6, dtype=np.float64)
starts = np.array([[5,2],[0,3]], dtype=np.int64)
print(circular_block_draws(e, dates, 3, starts))

[[5. 0. 1. 2. 3. 4.]
 [0. 1. 2. 3. 4. 5.]]

>>> dates = np.array([0,2,5,7,9,11], dtype=np.int64)
e = np.arange(6, dtype=np.float64)
starts = np.array([[7],[3]], dtype=np.int64)
print(circular_block_draws(e, dates, 10, starts))

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 39, in run
    v = eval(compile(ast.Expression(last.value),
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<repl>", line 4, in <module>
  File "<repl>", line 21, in circular_block_draws
ValueError: row concatenation shorter than output length

[error raised]
>>> pos = dates - dates[0]
for s in (7,3):
    rel = (pos - s) % (dates[-1]-dates[0]+1)
    idx = np.nonzero(rel < 10)[0]
    print(s, list(rel), list(idx))

7 [np.int64(5), np.int64(7), np.int64(10), np.int64(0), np.int64(2), np.int64(4)] [np.int64(0), np.int64(1), np.int64(3), np.int64(4), np.int64(5)]
3 [np.int64(9), np.int64(11), np.int64(2), np.int64(4), np.int64(6), np.int64(8)] [np.int64(0), np.int64(2), np.int64(3), np.int64(4), np.int64(5)]

>>> dates = np.array([0,2,5,7,9,11], dtype=np.int64)
e = np.arange(6, dtype=np.float64)
starts = np.array([[7],[3]], dtype=np.int64)
print(circular_block_draws(e, dates, 12, starts))

[[3. 4. 5. 0. 1. 2.]
 [2. 3. 4. 5. 0. 1.]]

```
<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Draw each start block circularly by offset and return the first e.shape[0] values.

    Uses double precision. Costs O(rows*starts*N log N) due to sorting selected
    circular offsets, where N is the number of aligned observations.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts)
    if e.ndim != 1 or dates.ndim != 1 or starts.ndim != 2:
        raise ValueError("expected 1-D e/dates and 2-D starts")
    if e.shape[0] != dates.shape[0]:
        raise ValueError("e and dates must have matching length")

    pos = dates - dates[0]
    span = int(dates[-1] - dates[0] + 1)
    n = e.shape[0]
    out = np.empty((starts.shape[0], n), dtype=np.float64)

    for r in range(starts.shape[0]):
        parts = []
        for start in starts[r]:
            s = int(start)
            rel = (pos - s) % span
            idx = np.nonzero(rel < block)[0]
            if idx.size:
                idx = idx[np.argsort(rel[idx], kind="stable")]
                parts.append(e[idx])
        row = np.concatenate(parts) if parts else np.empty(0, dtype=np.float64)
        if row.size < n:
            raise ValueError("row concatenates to fewer than n values")
        out[r, :] = row[:n]
    return out
