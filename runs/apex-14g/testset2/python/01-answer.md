<!-- profile=inkling-pi qid=1 wall=212.2s completion_tokens=9893 rounds=4 execs=3 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T05:46:50 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    # Empty input returns shape (B, 0)
    if n == 0:
        return np.empty((B, 0), dtype=np.int64)
    generator = np.random.Generator(np.random.PCG64(int(seed)))
    groups = {}
    for i in range(n):
        key = (labels[i], strata[i])
        groups.setdefault(key, []).append(i)
    out = np.empty((B, n), dtype=np.int64)
    col = 0
    for key in sorted(groups.keys(), key=lambda k: (k[0], k[1])):
        positions = np.array(groups[key], dtype=np.int64)
        k = len(positions)
        choice = generator.choice(positions, size=(B, k), replace=True)
        out[:, col:col + k] = choice.astype(np.int64, copy=False)
        col += k
    return out

# quick smoke test
labels = np.array(['b', 'a', 'a', 'b', 'a|1'])
strata = np.array([1, 0, 0, 0, 2])
print(boot_indices(labels, strata, 10, 123).dtype, boot_indices(labels, strata, 10, 123).shape)
print(boot_indices(np.array([]), np.array([]), 5, 0).shape)
print(np.array([1.2,2.0,float('nan')]))
int64 (10, 5)
(5, 0)
[1.2 2.  nan]

>>> labels = np.array(['b', 'a', 'a', 'b', 'a|1'])
strata = np.array([1, 0, 0, 0, 2])
try:
    labels[:] = labels
except Exception as e:
    pass
out = boot_indices(labels, strata, 3, 123)
print(out.dtype, out.shape)
# check output equals saved reference (stable reproducible across calls? same process)
print(boot_indices(labels, strata, 3, 123))
# test basic empty groups with positions and one-dimensional shapes
for k in [0]:
    pass
print('B=0 shape', boot_indices(labels, strata, 0, 123).shape)
# empty input dtype
print(boot_indices(np.array([]), np.array([]), 4, 123).dtype)
# numeric labels floats
print(boot_indices(np.array([2.0,1.0,1.0]), np.array([1.0,0.0,0.0]), 2, 9)[:,0] if False else boot_indices(np.array([2.0,1.0,1.0]), np.array([1.0,0.0,0.0]), 2, 9))
int64 (3, 5)
[[1 2 4 3 0]
 [2 1 4 3 0]
 [2 1 4 3 0]]
B=0 shape (0, 5)
int64
[[1 2 0]
 [2 1 0]]

>>> import numpy as np

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    generator = np.random.Generator(np.random.PCG64(int(seed)))
    if n == 0:
        return np.empty((B, 0), dtype=np.int64)
    groups = {}
    for i in range(n):
        key = (labels[i], strata[i])
        groups.setdefault(key, []).append(i)
    out = np.empty((B, n), dtype=np.int64)
    col = 0
    for key in sorted(groups, key=lambda k: (k[0], k[1])):
        positions = np.array(groups[key], dtype=np.int64)
        size = len(positions)
        choice = generator.choice(positions, size=(B, size), replace=True)
        out[:, col:col + size] = choice.astype(np.int64, copy=False)
        col += size
    return out
# internal delimiter separated pair
labels = np.array(['a|1', 'a', 'a|1', '1a'])
strata = np.array([0, 0, 1, 1])
print(boot_indices(labels, strata, 7, 5))
# sorted strings/ints/duplicated, positions ascending
print(boot_indices(np.array(['b','a','a','b','b']), np.array([0,1,0,1,1]), 3, 5))
# stable across calls
print((boot_indices(labels,strata,2,3)==boot_indices(labels,strata,2,3)).all())
[[3 1 0 2]
 [3 1 0 2]
 [3 1 0 2]
 [3 1 0 2]
 [3 1 0 2]
 [3 1 0 2]
 [3 1 0 2]]
[[2 1 0 4 4]
 [2 1 0 3 4]
 [2 1 0 3 4]]
True

```
<!-- answer -->
import numpy as np


def boot_indices(labels, strata, B, seed):
    """Group positions by exact (label, stratum) pair and draw one resample
    for each cell with replacements.

    Positions are visited in ascending pair order and printed columns are filled in
    ascending position order. Exactly one generator.choice call is made per cell.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = int(labels.shape[0])
    generator = np.random.Generator(np.random.PCG64(int(seed)))
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out

    groups = {}
    for i in range(n):
        groups.setdefault((labels[i], strata[i]), []).append(i)

    col = 0
    for key in sorted(groups, key=lambda k: (k[0], k[1])):
        positions = np.asarray(groups[key], dtype=np.int64)
        width = positions.size
        choice = generator.choice(positions, size=(B, width), replace=True)
        out[:, col:col + width] = choice.astype(np.int64, copy=False)
        col += width

    return out