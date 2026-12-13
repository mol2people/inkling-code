"""Checks for test set II, Python half. Run from this directory: python3 check.py

Only ../prompts.jsonl or ../questions.md is given to a solver. This file is
evaluation code. Each question is checked against an independent reference
(brute force, dense linear algebra, or high-precision Decimal), not against the
solution file itself.
"""
from __future__ import annotations

import runpy
import sys
import traceback
import warnings
from decimal import Decimal as Dec, localcontext
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose

ROOT = Path(__file__).resolve().parent
_CACHE = {}


def sol(i, name):
    if i not in _CACHE:
        _CACHE[i] = runpy.run_path(str(ROOT / "solutions" / f"q{i:02d}.py"))
    return _CACHE[i][name]


def eq(actual, expected, rtol=1e-7, atol=0.0, **kw):
    assert_allclose(np.asarray(actual, dtype=float), np.asarray(expected, dtype=float),
                    rtol=rtol, atol=atol, equal_nan=True, **kw)


def exact(actual, expected):
    a = np.asarray(actual)
    b = np.asarray(expected)
    if a.dtype.kind in "fc" and b.dtype.kind in "fc":
        ok = np.array_equal(a, b, equal_nan=True)
    else:
        ok = np.array_equal(a, b)
    assert ok, f"expected {b!r}, got {a!r}"


def raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return
    raise AssertionError(f"{fn} did not raise {exc.__name__}")


CASES = []


def case(i):
    def deco(fn):
        CASES.append((i, fn))
        return fn
    return deco


# ---------------------------------------------------------------- question 1
@case(1)
def t01():
    f = sol(1, "boot_indices")
    rng = np.random.default_rng(0)

    def ref(labels, strata, B, seed):
        labels = np.asarray(labels)
        strata = np.asarray(strata)
        n = labels.shape[0]
        out = np.empty((B, n), dtype=np.int64)
        if n == 0:
            return out
        rng_ = np.random.Generator(np.random.PCG64(int(seed)))
        keys = sorted(set(zip(labels.tolist(), strata.tolist())))
        for lab, st in keys:
            idx = np.array([j for j in range(n)
                            if labels[j] == lab and strata[j] == st], dtype=np.int64)
            out[:, idx] = rng_.choice(idx, size=(B, len(idx)), replace=True)
        return out

    labels = rng.choice(["z", "a", "m"], size=37)
    strata = rng.integers(0, 3, size=37)
    got = f(labels, strata, 9, 12345)
    assert got.dtype == np.int64 and got.shape == (9, 37)
    exact(got, ref(labels, strata, 9, 12345))
    exact(f(labels, strata, 9, 12345), got)
    assert not np.array_equal(f(labels, strata, 9, 12346), got)

    # delimiter-bearing strings: combined string keys would merge cells
    labels = np.array(["a|b", "a", "b", "a|b", "b"])
    strata = np.array(["c", "a|b", "c", "a|b", "c"])
    got = f(labels, strata, 4, 3)
    exact(got, ref(labels, strata, 4, 3))
    for j in range(len(labels)):
        members = np.flatnonzero((labels == labels[j]) & (strata == strata[j]))
        assert np.all(np.isin(got[:, j], members))

    z = f(np.array([], dtype=float), np.array([], dtype=float), 3, 0)
    assert z.shape == (3, 0) and z.dtype == np.int64

    # singleton cell and float keys
    labels = np.array([2.5, 2.5, 1.0])
    strata = np.array([7.0, 7.0, 7.0])
    exact(f(labels, strata, 6, 11), ref(labels, strata, 6, 11))
    one = f(np.array([5]), np.array([1]), 2, 0)
    assert one.shape == (2, 1) and np.all(one == 0)


# ---------------------------------------------------------------- question 2
def dec_profile(y, t, phi):
    with localcontext() as ctx:
        ctx.prec = 80
        Y = [Dec(float(v)) for v in y]
        P = Dec(float(phi))
        n = len(Y)
        S = Y[0] ** 2
        ld = Dec(0)
        for i in range(1, n):
            g = int(round(float(t[i] - t[i - 1])))
            q = P ** g
            om = 1 - q * q
            S += (Y[i] - q * Y[i - 1]) ** 2 / om
            ld += om.ln()
        sig = S / n
        return sig, n * sig.ln() + ld


@case(2)
def t02():
    f = sol(2, "ar1_profile")
    cases = [
        ([1.0, -2.0, 3.0], [0, 1, 2], 0.9),
        ([0.5, 0.25, -1.5, 2.0], [0, 1, 4, 1000000], 0.5),
        ([1.0, -2.0, 3.0], [0, 1, 2], 1.0 - 1e-13),
        ([1.0, -2.0, 3.0], [0, 1, 3], 0.0),
        ([2.0], [7], 0.99),
        ([1e200, -1e200, 3e200], [0, 5, 9], 0.7),
        ([1e-200, 2e-200], [0, 2], 0.99999),
        ([0.0, 0.0, 0.0], [0, 1, 2], 0.8),
    ]
    for y, t, phi in cases:
        nll = f(y, t, phi)
        if all(v == 0.0 for v in y):
            assert nll == -np.inf
            continue
        _, rn = dec_profile(y, t, phi)
        eq(nll, float(rn), rtol=1e-12,
           atol=1e-12 * max(1.0, abs(float(rn))))
        assert np.isfinite(nll)

    # preservation
    y = np.array([1.0, 2.0, 3.0])
    t = np.array([0, 2, 5])
    y0, t0 = y.copy(), t.copy()
    f(y, t, 0.5)
    exact(y, y0)
    exact(t, t0)


# ---------------------------------------------------------------- question 3
@case(3)
def t03():
    f = sol(3, "paired_diff")
    raises(lambda: f(np.zeros(3), np.zeros(3), np.zeros((2, 4)), np.zeros((2, 4))))
    raises(lambda: f(np.zeros(3), np.zeros(3), np.zeros((2, 3)), np.zeros((3, 3))))
    raises(lambda: f(np.zeros(3), np.zeros(3), np.zeros((2, 3)), np.zeros(2)))

    point_a = np.array([1.0, np.nan, 3.0, 4.0])
    point_b = np.array([0.0, 2.0, 1.0, np.nan])
    A = np.array([[1.0, 1.0, 10.0, 2.0],
                  [2.0, 2.0, 20.0, 2.0],
                  [3.0, 3.0, 30.0, 2.0],
                  [np.nan, np.nan, np.nan, np.nan]])
    B = np.array([[0.0, 0.0, 1.0, 1.0],
                  [0.0, 1.0, 1.0, 1.0],
                  [1.0, 1.0, 1.0, 0.5],
                  [0.0, 0.0, 0.0, 0.0]])
    diff, lo, hi, nb = f(point_a, point_b, A, B)
    # rows 0..2 survive, row 3 is all-NaN in A; columns 0 and 2 survive
    assert nb == 3
    eq(diff, [1.0, 2.0])
    D = A[:3][:, [0, 2]] - B[:3][:, [0, 2]]
    eq(lo, np.percentile(D, 2.5, axis=0), rtol=1e-12)
    eq(hi, np.percentile(D, 97.5, axis=0), rtol=1e-12)

    # hand-checked single draw: percentiles equal the draw
    diff, lo, hi, nb = f(np.array([3.0]), np.array([1.0]),
                         np.array([[5.0]]), np.array([[2.0]]))
    assert nb == 1 and diff[0] == 2.0 and lo[0] == 3.0 and hi[0] == 3.0

    # no surviving draw
    diff, lo, hi, nb = f(np.array([1.0, 2.0]), np.array([1.0, 2.0]),
                         np.full((2, 2), np.nan), np.zeros((2, 2)))
    assert nb == 0 and diff.shape == (2,) and np.all(np.isnan(lo)) and np.all(np.isnan(hi))

    # no surviving column
    diff, lo, hi, nb = f(np.array([np.nan]), np.array([1.0]),
                         np.array([[1.0]]), np.array([[0.0]]))
    assert nb == 0 and diff.shape == (0,) and lo.shape == (0,)

    # columns with all-NaN draws become NaN
    A = np.array([[np.nan, 1.0], [np.nan, 2.0], [np.nan, 3.0]])
    B = np.zeros((3, 2))
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        diff, lo, hi, nb = f(np.array([1.0, 1.0]), np.array([0.0, 0.0]), A, B)
    assert np.isnan(lo[0]) and np.isnan(hi[0]) and nb == 3
    eq(lo[1], np.percentile([1.0, 2.0, 3.0], 2.5), rtol=1e-12)

    # a row with finite A but all-NaN B is not kept: support is per matrix
    A2 = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    B2 = np.array([[0.0, 0.0], [np.nan, np.nan], [1.0, 1.0]])
    diff, lo, hi, nb = f(np.array([1.0, 1.0]), np.array([0.0, 0.0]), A2, B2)
    assert nb == 2
    eq(lo, [np.percentile([1.0, 4.0], 2.5), np.percentile([2.0, 5.0], 2.5)],
       rtol=1e-12)

    # no row survives: diff is returned, bounds are NaN with the same length as
    # diff, and the kept-row count is 0
    A3 = np.array([[np.nan, np.nan], [np.nan, np.nan]])
    B3 = np.array([[1.0, 1.0], [2.0, 2.0]])
    diff, lo, hi, nb = f(np.array([1.0, 2.0]), np.array([0.0, 1.0]), A3, B3)
    assert nb == 0 and diff.shape == (2,) and lo.shape == (2,)
    eq(diff, [1.0, 1.0], rtol=1e-12)
    assert np.all(np.isnan(lo)) and np.all(np.isnan(hi))

    A0, B0 = A.copy(), B.copy()
    f(np.array([1.0, 1.0]), np.array([0.0, 0.0]), A, B)
    exact(A, A0)
    exact(B, B0)


# ---------------------------------------------------------------- question 4
def rcs_d2_ref(x, knots):
    a, b, c, d = (float(v) for v in knots)
    norm = (d - a) ** 2
    x = min(float(x), d)
    out = []
    for u in (a, b):
        h = max(x - u, 0.0) - (d - u) / (d - c) * max(x - c, 0.0) \
            + (c - u) / (d - c) * max(x - d, 0.0)
        out.append(6.0 * h / norm)
    return out


@case(4)
def t04():
    f = sol(4, "rcs_d2")
    knots = np.array([25.0, 42.0, 52.0, 65.0])
    x = np.array([-1e6, 0.0, 25.0, 25.0 + 1e-9, 30.0, 41.9, 42.0, 47.0,
                  51.9, 52.0, 60.0, 64.999, 65.0, 65.0 + 1e-9, 80.0, 1e9])
    got = f(x, knots)
    assert got.shape == (x.size, 2)
    for i, v in enumerate(x):
        eq(got[i], rcs_d2_ref(v, knots), rtol=1e-12, atol=1e-14)
    # exact zeros outside the knot range
    assert np.all(f(np.array([-1e300, 0.0, 25.0]), knots) == 0.0)
    assert np.all(f(np.array([65.0, 1e9, 1e300]), knots) == 0.0)
    # huge finite x, and the last knot, must give exact zeros (no cancellation)
    big = f(np.array([1e12, 1e15, 1e300]), knots)
    assert np.all(big == 0.0), big
    # non-finite propagation, empty, singleton
    g = f(np.array([np.nan, np.inf, -np.inf, 40.0]), knots)
    assert np.all(np.isnan(g[:3])) and np.all(np.isfinite(g[3]))
    assert f(np.array([]), knots).shape == (0, 2)
    assert f(np.array([40.0]), knots).shape == (1, 2)
    # C^1 continuity of the second derivative at the knots
    left, right = f(np.array([65.0 - 1e-9]), knots), f(np.array([65.0]), knots)
    eq(left, right, atol=1e-6)
    # other knots
    k2 = np.array([0.0, 1.0, 2.0, 5.0])
    for v in [-3.0, 0.5, 1.5, 2.5, 4.999999, 5.0]:
        eq(f(np.array([v]), k2)[0], rcs_d2_ref(v, k2), rtol=1e-12, atol=1e-14)


# ---------------------------------------------------------------- question 5
def bt_ref(dates, e, freqs, max_lag):
    dates = np.asarray(dates, dtype=float)
    e = np.asarray(e, dtype=float)
    n = e.size
    if n == 0:
        return np.full(np.asarray(freqs, dtype=float).shape, np.nan)
    span = int(dates[-1] - dates[0])
    L = min(int(max_lag), span)
    g = [float(np.mean(e * e))]
    for k in range(1, L + 1):
        vals = [e[i] * e[j] for i in range(n) for j in range(i + 1, n)
                if dates[j] - dates[i] == k]
        g.append(float(np.mean(vals)) if vals else 0.0)
    out = []
    for fq in freqs:
        s = g[0]
        for k in range(1, L + 1):
            s += 2.0 * (1.0 - k / (L + 1.0)) * g[k] * np.cos(2 * np.pi * fq * k)
        out.append(s)
    return np.array(out)


@case(5)
def t05():
    f = sol(5, "bt_spectrum")
    rng = np.random.default_rng(1)
    for n, max_lag in [(40, 10), (2, 3), (13, 20), (50, 1)]:
        dates = np.sort(rng.choice(np.arange(0, 120), size=n, replace=False)).astype(float)
        e = rng.normal(size=n)
        freqs = np.array([0.0, 1 / 35.0, 0.5, 0.0321])
        eq(f(dates, e, freqs, max_lag), bt_ref(dates, e, freqs, max_lag), rtol=1e-12, atol=1e-14)

    # gap-free sanity: lag-1 autocovariance of a shift
    dates = np.arange(10.0)
    e = np.ones(10)
    got = f(dates, e, np.array([0.0]), 3)
    eq(got, [1.0 + 2 * (0.75 + 0.5 + 0.25)])

    # empty lag contributes nothing (date gap larger than max_lag)
    dates = np.array([0.0, 10.0, 20.0])
    e = np.array([1.0, 2.0, 3.0])
    eq(f(dates, e, np.array([0.0, 0.1]), 2), [np.mean(e * e)] * 2, rtol=1e-12)

    # input preservation
    d0, e0 = dates.copy(), e.copy()
    f(dates, e, np.array([0.1]), 2)
    exact(dates, d0)
    exact(e, e0)

    # n = 0: NaN at every frequency; n = 1: span and L are 0, g0 = e[0]**2
    out = f(np.array([], dtype=float), np.array([], dtype=float),
            np.array([0.0, 0.25]), 4)
    assert out.shape == (2,) and np.all(np.isnan(out))
    out = f(np.array([9.0]), np.array([3.0]), np.array([0.0, 0.25, 0.5]), 4)
    eq(out, [9.0, 9.0, 9.0], rtol=1e-12)

    # no n by n allocation: peak traced memory must stay far below n**2 doubles
    n = 6000
    dates = np.arange(n, dtype=float) * 1.0
    e = rng.normal(size=n)
    freqs = np.linspace(0.0, 0.5, 7)
    import tracemalloc
    tracemalloc.start()
    base, _ = tracemalloc.get_traced_memory()
    tracemalloc.reset_peak()
    f(dates, e, freqs, 20)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    used = peak - base
    assert used < 6_000_000, f"peak allocation {used / 1e6:.1f} MB suggests an n by n array"


# ---------------------------------------------------------------- question 6
def band_ref(age, sex, edges):
    age = np.asarray(age, float)
    sex = np.asarray(sex, float)
    edges = np.asarray(edges, float)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    for a, s in zip(age, sex):
        if not (np.isfinite(a) and np.isfinite(s)) or s not in (0.0, 1.0):
            continue
        if a < edges[0] or a >= edges[-1]:
            continue
        k = int(np.searchsorted(edges, a, side="right") - 1)
        counts[k, 0 if s == 1.0 else 1] += 1
    return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)


@case(6)
def t06():
    f = sol(6, "band_counts")
    edges = np.array([20.0, 35.0, 45.0, 60.0])
    age = np.array([20.0, 34.999, 35.0, 44.9, 45.0, 59.999, 60.0, 19.9, np.nan,
                    40.0, 40.0, 40.0])
    sex = np.array([1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, np.nan])
    c, sh = f(age, sex, edges)
    cr, shr = band_ref(age, sex, edges)
    exact(c, cr)
    exact(sh, shr)
    assert c.dtype == np.int64 and sh.dtype == bool
    assert c.shape == (3, 2)
    # hand check: band 0 rows 20(1), 34.999(0) -> (1,1); band1 35(1),44.9(0),
    # 40(1),40(0) -> (2,2); band2 45(1),59.999(0) -> (1,1)
    exact(c, [[1, 1], [2, 2], [1, 1]])
    exact(sh, [True, True, True])
    # invalid sex and out-of-range ages drop out
    c, sh = f(np.array([20.0, 20.0]), np.array([2.0, -1.0]), edges)
    exact(c, np.zeros((3, 2), dtype=np.int64))
    exact(sh, np.zeros(3, dtype=bool))
    # empty and single band
    c, sh = f(np.array([]), np.array([]), np.array([0.0, 1.0]))
    exact(c, np.zeros((1, 2), dtype=np.int64))
    exact(sh, np.zeros(1, dtype=bool))
    # shared requires both sexes
    c, sh = f(np.array([0.5, 0.5, 0.5]), np.array([1.0, 1.0, 1.0]), np.array([0.0, 1.0]))
    exact(c, [[3, 0]])
    exact(sh, [False])


# ---------------------------------------------------------------- question 7
def windows_ref(days):
    d = sorted(int(v) for v in days)
    cand = [s for s in d
            if all(sum(1 for v in d if s + 30 * b <= v < s + 30 * (b + 1)) >= 10
                   for b in range(6))
            and sum(1 for v in d if s <= v < s + 180) >= 90]
    out = []
    for s in cand:
        if not out or s >= out[-1] + 180:
            out.append(s)
    return tuple(out)


@case(7)
def t07():
    f = sol(7, "window_starts")

    def make_window(s, per_block=15):
        return np.concatenate([np.arange(s + 30 * b, s + 30 * b + per_block)
                               for b in range(6)]).astype(np.int64)

    assert f(np.array([], dtype=np.int64)) == ()
    assert f(np.arange(89, dtype=np.int64)) == ()
    # 90 days spread 15 per block from day 5: only s=5 works
    d = make_window(5)
    assert f(d) == (5,)
    # zero is a valid start
    d = make_window(0)
    assert f(d) == (0,)
    # dense days through 400 -> starts 0 and 180 only
    d = np.arange(0, 401, dtype=np.int64)
    assert f(d) == (0, 180)
    # right-open block boundary
    d = np.array(sorted(set(list(range(0, 90)) + list(range(90, 180, 2)))), dtype=np.int64)
    assert f(d) == windows_ref(d)
    # no block-5 capacity
    d = np.arange(0, 160, dtype=np.int64)
    assert f(d) == windows_ref(d)
    # 89 days in a window is not enough
    d = np.concatenate([make_window(0, per_block=15)[:-1]])
    assert f(d) == windows_ref(d)
    # repeated windows need a 180-day gap
    d = np.concatenate([make_window(0), make_window(179), make_window(400)])
    assert f(d) == windows_ref(d)
    # irregular sparse qualifying structure
    rng = np.random.default_rng(3)
    for _ in range(5):
        d = np.unique(rng.integers(0, 900, size=400)).astype(np.int64)
        assert f(d) == windows_ref(d)
    # input preservation
    d0 = d.copy()
    f(d)
    exact(d, d0)


# ---------------------------------------------------------------- question 8
def adjust_ref(p):
    p = np.asarray(p, float)
    bh = np.full(p.shape, np.nan)
    holm = np.full(p.shape, np.nan)
    ok = np.flatnonzero(np.isfinite(p))
    m = ok.size
    if m == 0:
        return bh, holm
    pv = np.clip(p[ok], 0, 1)
    order = np.argsort(pv, kind="mergesort")
    ranked = pv[order]
    bhv, hv = [], []
    for r in range(1, m + 1):
        bhv.append(min(1.0, ranked[r - 1] * m / r))
        hv.append(min(1.0, ranked[r - 1] * (m - r + 1)))
    # right-to-left cumulative min
    for r in range(m - 2, -1, -1):
        bhv[r] = min(bhv[r], bhv[r + 1])
    for r in range(1, m):
        hv[r] = max(hv[r], hv[r - 1])
    bh[ok[order]] = bhv
    holm[ok[order]] = hv
    return bh, holm


@case(8)
def t08():
    f = sol(8, "adjust_pvalues")
    p = np.array([0.01, 0.04, 0.03, 0.002])
    bh, ho = f(p)
    eq(bh, [0.02, 0.04, 0.04, 0.008], rtol=1e-12)
    eq(ho, [0.03, 0.06, 0.06, 0.008], rtol=1e-12)

    p = np.array([0.5, np.nan, 0.5, 0.5, 2.0, -1.0])
    bh, ho = f(p)
    bhr, hor = adjust_ref(p)
    eq(bh, bhr, rtol=1e-12)
    eq(ho, hor, rtol=1e-12)
    assert np.isnan(bh[1]) and np.isnan(ho[1])
    assert bh[0] == bh[2] == bh[3]  # ties get the same adjusted value

    rng = np.random.default_rng(4)
    p = rng.uniform(-0.1, 1.1, size=200)
    p[rng.random(200) < 0.1] = np.nan
    bh, ho = f(p)
    bhr, hor = adjust_ref(p)
    eq(bh, bhr, rtol=1e-12, atol=1e-15)
    eq(ho, hor, rtol=1e-12, atol=1e-15)
    assert bh.shape == p.shape and bh.dtype == np.float64

    bh, ho = f(np.array([np.nan, np.nan]))
    assert np.all(np.isnan(bh)) and np.all(np.isnan(ho))
    bh, ho = f(np.array([]))
    assert bh.shape == (0,) and ho.shape == (0,)
    bh, ho = f(np.array([0.3]))
    assert bh[0] == 0.3 and ho[0] == 0.3
    p0 = p.copy()
    f(p)
    exact(p, p0)


# ---------------------------------------------------------------- question 9
def dec_solve(A, b):
    n = len(b)
    M = [[Dec(A[i][j]) for j in range(n)] + [Dec(b[i])] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        assert abs(M[piv][c]) > 0
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, n):
            fac = M[r][c] / M[c][c]
            if fac != 0:
                for k in range(c, n + 1):
                    M[r][k] -= fac * M[c][k]
    x = [Dec(0)] * n
    for i in range(n - 1, -1, -1):
        acc = M[i][n]
        for j in range(i + 1, n):
            acc -= M[i][j] * x[j]
        x[i] = acc / M[i][i]
    return x


def rts_ref(y, t, var, phi, noise):
    with localcontext() as ctx:
        ctx.prec = 60
        n = len(y)
        Dv, Dp, Dn = Dec(float(var)), Dec(float(phi)), Dec(float(noise))
        Vx = [[Dv * Dp ** abs(Dec(float(t[i] - t[j]))) for j in range(n)] for i in range(n)]
        Vy = [[Vx[i][j] + (Dn if i == j else Dec(0)) for j in range(n)] for i in range(n)]
        w = dec_solve(Vy, [Dec(float(v)) for v in y])
        ms = [sum(Vx[i][j] * w[j] for j in range(n)) for i in range(n)]
        # Vx Vy^{-1} Vx diagonal, via columnwise solves
        Z = [[dec_solve(Vy, [Vx[k][j] for k in range(n)])[i] for j in range(n)]
             for i in range(n)]  # Z = Vy^{-1} Vx, rows i
        ps = []
        for i in range(n):
            acc = Vx[i][i]
            for j in range(n):
                acc -= Vx[i][j] * Z[j][i]
            ps.append(acc)
        return [float(v) for v in ms], [float(v) for v in ps]


@case(9)
def t09():
    f = sol(9, "rts_smooth")
    cases = [
        ([1.5], [7.0], 2.0, 0.7, 0.3),
        ([1.0, -1.0, 0.5, 2.0], [0, 1, 3, 4], 1.3, 0.7, 0.2),
        ([0.3, 0.2, -0.1, 0.4, 0.0], [0, 2, 3, 10, 11], 2.0, 0.99, 0.05),
        ([1.0, 0.0], [0, 1000], 1.0, 0.999, 0.1),
        ([1.0, -1.0, 2.0], [0, 1, 2], 1.0, 1.0 - 1e-9, 1e-3),
        ([1.0, -1.0], [0, 1], 1.0, 1.0 - 1e-13, 1e-12),
        ([1.0, 2.0, 3.0], [0, 1, 2], 1e-6, 0.5, 1e-6),
    ]
    for y, t, var, phi, noise in cases:
        ms, ps = f(y, t, var, phi, noise)
        rm, rp = rts_ref(y, t, var, phi, noise)
        ms, ps = np.asarray(ms), np.asarray(ps)
        assert ms.shape == (len(y),) and ps.shape == (len(y),)
        eq(ms, rm, rtol=1e-6, atol=1e-12)
        eq(ps, rp, rtol=1e-6, atol=1e-18)
        assert np.all(ps >= 0.0) and np.all(np.isfinite(ps))

    # P is never above the marginal variance
    y = np.array([0.1, -0.2, 0.3, 0.0, 0.5])
    t = np.array([0, 1, 2, 5, 9])
    ms, ps = f(y, t, 2.0, 0.9, 0.5)
    assert np.all(ps <= 2.0 + 1e-12)
    # exact interpolation limit: tiny noise pulls the mean to the observation
    ms, _ = f(np.array([1.0, -2.0, 3.0]), np.array([0, 1, 2]), 5.0, 0.6, 1e-12)
    eq(ms, [1.0, -2.0, 3.0], atol=1e-6)
    y0, t0 = y.copy(), t.copy()
    f(y, t, 2.0, 0.9, 0.5)
    exact(y, y0)
    exact(t, t0)


# --------------------------------------------------------------- question 10
def cbd_ref(e, dates, block, starts):
    e = np.asarray(e, float)
    dates = np.asarray(dates, np.int64)
    starts = np.asarray(starts, np.int64)
    span = int(dates[-1] - dates[0]) + 1
    pos = dates - dates[0]
    out = np.empty((starts.shape[0], e.size))
    for r in range(starts.shape[0]):
        vals = []
        for s in starts[r]:
            rel = (pos - int(s)) % span
            sel = np.flatnonzero(rel < block)
            sel = sel[np.argsort(rel[sel], kind="stable")]
            vals.extend(e[sel].tolist())
        out[r] = np.asarray(vals)[:e.size]
    return out


@case(10)
def t10():
    f = sol(10, "circular_block_draws")
    e = np.array([10.0, 11.0, 13.0, 17.0, 18.0])
    dates = np.array([0, 1, 3, 7, 8])
    starts = np.array([[7, 0, 7], [0, 4, 8]])
    got = f(e, dates, 4, starts)
    assert got.shape == (2, 5)
    eq(got, cbd_ref(e, dates, 4, starts))
    # explicit wrap check, first segment of row 0
    eq(got[0], [17.0, 18.0, 10.0, 11.0, 10.0])

    # gap-free calendar: block draws are contiguous circular segments
    e = np.arange(6.0)
    dates = np.arange(6)
    got = f(e, dates, 3, np.array([[5, 5], [1, 1]]))
    eq(got, [[5, 0, 1, 5, 0, 1], [1, 2, 3, 1, 2, 3]])
    got = f(e, dates, 10, np.array([[4]]))
    eq(got, [np.r_[e[4:], e[:4]]])
    # irregular calendar with wrap and a segment shorter than n
    e = np.array([1.0, 2.0, 4.0, 8.0, 16.0, 32.0])
    dates = np.array([0, 2, 3, 5, 7, 9])
    starts = np.array([[0, 4, 8, 2, 6]])
    got = f(e, dates, 2, starts)
    eq(got, cbd_ref(e, dates, 2, starts))
    e0, d0, s0 = e.copy(), dates.copy(), starts.copy()
    f(e, dates, 2, starts)
    exact(e, e0)
    exact(dates, d0)
    exact(starts, s0)


# --------------------------------------------------------------- question 11
@case(11)
def t11():
    f = sol(11, "reml_subspace_nll")
    rng = np.random.default_rng(7)

    def dense(z, Q, t, v1, p1, v2, p2, v0):
        dt = np.abs(t[:, None] - t[None, :])
        with np.errstate(all="ignore"):
            S = v1 * (Q.T @ (p1 ** dt) @ Q) + v2 * (Q.T @ (p2 ** dt) @ Q) + v0 * np.eye(Q.shape[1])
        L = np.linalg.cholesky(S)
        a = np.linalg.solve(L, z)
        return np.sum(np.log(np.diag(L))) + 0.5 * (a @ a)

    for n, r in [(60, 5), (30, 1), (200, 8)]:
        t = np.sort(rng.choice(np.arange(0, 500), size=n, replace=False)).astype(np.int64)
        Q = np.linalg.qr(rng.normal(size=(n, r)))[0]
        z = rng.normal(size=r)
        for pars in [(1.2, 0.8, 0.4, 0.97, 0.0),
                     (0.5, 0.6, 0.0, 0.9, 0.3),
                     (1e-3, 0.3, 2e-2, 0.99, 1e-4)]:
            eq(f(z, Q, t, *pars), dense(z, Q, t.astype(float), *pars), rtol=1e-10, atol=1e-12)

    # singular S -> +inf
    n, r = 10, 2
    t = np.arange(n)
    Q = np.linalg.qr(rng.normal(size=(n, r)))[0]
    z = rng.normal(size=r)
    assert f(z, Q, t, 0.0, 0.5, 0.0, 0.8, 0.0) == np.inf
    # non-finite input -> +inf
    zz = z.copy()
    zz[0] = np.nan
    assert f(zz, Q, t, 1.0, 0.5, 1.0, 0.8, 0.1) == np.inf

    # no n by n allocation for a large n
    n, r = 6000, 4
    t = np.arange(n)
    Q = np.linalg.qr(rng.normal(size=(n, r)))[0]
    z = rng.normal(size=r)
    import tracemalloc
    tracemalloc.start()
    base, _ = tracemalloc.get_traced_memory()
    tracemalloc.reset_peak()
    val = f(z, Q, t, 1.0, 0.999, 0.5, 0.98, 0.01)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    used = peak - base
    assert np.isfinite(val)
    assert used < 60_000_000, f"peak allocation {used / 1e6:.1f} MB suggests an n by n array"


# --------------------------------------------------------------- question 12
@case(12)
def t12():
    f = sol(12, "supplier_weight")
    rng = np.random.default_rng(11)

    def ref(dates, s, e):
        dates = np.asarray(dates, np.int64)
        s = np.asarray(s, float)
        e = np.asarray(e, float)
        ok = np.isfinite(s) & np.isfinite(e)
        if ok.sum() < 6:
            return np.nan
        d = dates[ok]
        ss = s[ok]
        ee = e[ok]
        dt = np.diff(d)
        near = (dt >= 1) & (dt <= 3)
        if near.sum() < 5:
            return np.nan
        sc = np.sqrt(dt[near].astype(float))
        ds = np.diff(ss)[near] / sc
        de = np.diff(ee)[near] / sc
        dp = de - ds
        den = np.var(dp, ddof=1)
        if not np.isfinite(den) or den <= 1e-10:
            return np.nan
        cov = np.cov(de, dp, ddof=1)[0, 1]
        if not np.isfinite(cov):
            return np.nan
        return float(np.clip(cov / den, 0, 1))

    for n in [20, 12, 6, 40]:
        dates = np.cumsum(rng.integers(1, 5, size=n)).astype(np.int64)
        s = rng.normal(size=n)
        e = 0.7 * s + rng.normal(scale=0.5, size=n)
        s[rng.random(n) < 0.2] = np.nan
        e[rng.random(n) < 0.2] = np.nan
        eq(f(dates, s, e), ref(dates, s, e), rtol=1e-12, atol=1e-12)

    # count conditions
    assert np.isnan(f(np.arange(5), np.ones(5), np.ones(5)))
    dates = np.arange(6) * 4  # every gap is 4 -> no near gaps
    assert np.isnan(f(dates, np.ones(6), np.ones(6)))
    dates = np.array([0, 1, 2, 3, 4, 0 + 10])
    assert np.isnan(f(dates, np.ones(6), np.ones(6)))  # 4 near gaps only

    # identical series -> zero denominator -> NaN
    dates = np.arange(10)
    v = rng.normal(size=10)
    assert np.isnan(f(dates, v, v))
    assert np.isnan(f(dates, v, v + 3.0))

    # clipping: strong positive slope -> 1, negative slope -> 0
    dates = np.arange(12)

    def series_from_increments(inc):
        out = np.empty(len(inc) + 1)
        out[0] = 0.0
        out[1:] = np.cumsum(inc)
        return out

    rng2 = np.random.default_rng(5)
    step = rng2.normal(size=11)
    s = series_from_increments(step)
    e = series_from_increments(2.0 * step + 1e-6 * rng2.normal(size=11))
    assert f(dates, s, e) == 1.0
    e2 = series_from_increments(0.5 * step + 1e-6 * rng2.normal(size=11))
    assert f(dates, s, e2) == 0.0

    # tiny denominator -> NaN
    dates = np.arange(10)
    s = np.zeros(10)
    s[0] = 1e-8
    e = np.zeros(10)
    assert np.isnan(f(dates, s, e))

    # denominator just above the 1e-10 floor pins the ddof=1 convention: the
    # ddof=0 variance of dp is 8.8e-11 <= 1e-10 and would return NaN instead
    a = float(np.sqrt(4.4e-11))
    dates = np.arange(6)
    s = np.zeros(6)
    e = a * np.array([0.0, -2.0, -3.0, -3.0, -2.0, 0.0])
    assert np.var(np.diff(e), ddof=1) > 1e-10
    assert np.var(np.diff(e), ddof=0) <= 1e-10
    eq(f(dates, s, e), 1.0, rtol=1e-12)

    d0, s0, e0 = dates.copy(), s.copy(), e.copy()
    f(dates, s, e)
    exact(dates, d0)
    exact(s, s0)
    exact(e, e0)


# --------------------------------------------------------------- question 13
@case(13)
def t13():
    f = sol(13, "q_band")
    fq = np.array([0.028, 0.030, 0.032])
    P = np.array([1.0, 2.0, 1.0])
    Q = np.array([[1.0, 2.0, 1.0], [0.0, 1.0, 0.0], [2.0, 4.0, 2.0]])
    q, se, p = f(P, Q, fq, 0.028, 0.032, 0.004)
    eq(q, 0.006 / 0.004, rtol=1e-12)
    reps = np.array([0.006, 0.002, 0.012]) / 0.004
    eq(se, np.std(reps, ddof=1) / np.sqrt(3), rtol=1e-12)
    eq(p, (1 + np.count_nonzero(reps >= q)) / 4.0, rtol=1e-12)

    # band mask tolerance and exclusion
    fq = np.array([0.020, 0.028 - 1e-13, 0.030, 0.032 + 1e-13, 0.040])
    P = np.array([0.0, 1.0, 2.0, 1.0, 0.0])
    Q = np.tile(P, (5, 1))
    q, se, p = f(P, Q, fq, 0.028, 0.032, 0.004)
    assert np.isfinite(q) and se == 0.0
    assert p == 1.0  # all replicates equal q, `>=` counts them

    # fewer than two frequencies in band
    q, se, p = f(np.array([1.0]), np.ones((3, 1)), np.array([0.5]), 0.4, 0.45, 0.1)
    assert np.isnan(q) and np.isnan(se) and np.isnan(p)

    # non-finite replicates dropped; fewer than two left
    P = np.array([1.0, 2.0, 1.0])
    Q = np.array([[np.nan, 1.0, 1.0], [1.0, 1.0, np.nan], [1.0, 1.0, 1.0]])
    q, se, p = f(P, Q, fq[1:4], 0.028, 0.032, 0.004)
    assert np.isfinite(q) and np.isnan(se) and np.isnan(p)

    # a replicate that is exactly equal to q counts in the tail
    P = np.array([1.0, 1.0])
    Q = np.array([[1.0, 1.0], [0.0, 0.0]])
    q, se, p = f(P, Q, np.array([0.0, 0.1]), 0.0, 0.1, 0.1)
    assert p == 2.0 / 3.0 and se > 0.0


# --------------------------------------------------------------- question 14
@case(14)
def t14():
    f = sol(14, "peak_refine")
    periods = np.arange(25.0, 35.5, 0.5)
    freqs = 1.0 / periods
    f0 = 1.0 / 29.7
    P = 0.5 - 3000.0 * (freqs - f0) ** 2
    got = f(P, periods, freqs)
    eq(got, 29.7, rtol=1e-10)

    # peak at either boundary -> unrefined
    P = np.linspace(0.0, 1.0, periods.size)
    assert f(P, periods, freqs) == periods[-1]
    P = np.linspace(1.0, 0.0, periods.size)
    assert f(P, periods, freqs) == periods[0]

    # non-uniform frequencies: parabola through the three points, independent vertex
    fq = np.array([0.020, 0.030, 0.031, 0.034])
    P = np.array([0.0, 2.0, 1.5, 0.0])
    per = 1.0 / fq
    x = fq[:3]
    y = P[:3]
    V = np.vander(x - x[1], 3)
    a, b, _ = np.linalg.solve(V, y)
    xs = x[1] - b / (2 * a)
    assert a < 0 and x.min() <= xs <= x.max()
    eq(f(P, per, fq), 1.0 / xs, rtol=1e-12)

    # K=3 peak in the middle
    P = np.array([0.0, 2.0, 1.0])
    fq = np.array([0.02, 0.030, 0.031])
    per = 1.0 / fq
    got = f(P, per, fq)
    V = np.vander(fq - fq[1], 3)
    a, b, _ = np.linalg.solve(V, P)
    xs = fq[1] - b / (2 * a)
    eq(got, 1.0 / xs, rtol=1e-12)

    # ties: the FIRST index attaining the maximum decides. A tie across the
    # first boundary stays unrefined; a tie at the far end still fits through
    # the first maximiser's triple.
    fq = np.array([0.02, 0.03, 0.04, 0.05])
    per = 1.0 / fq
    P = np.array([2.0, 2.0, 0.5, 0.0])
    assert f(P, per, fq) == per[0]
    P = np.array([0.0, 0.5, 2.0, 2.0])
    x, y = fq[1:4], P[1:4]
    V = np.vander(x - x[1], 3)
    a, b, _ = np.linalg.solve(V, y)
    xs = x[1] - b / (2 * a)
    assert a < 0 and x.min() <= xs <= x.max()
    eq(f(P, per, fq), 1.0 / xs, rtol=1e-9)
    # interior tie: the fit uses the first maximiser's triple
    P = np.array([0.0, 2.0, 2.0, 1.0])
    x, y = fq[0:3], P[0:3]
    V = np.vander(x - x[1], 3)
    a, b, _ = np.linalg.solve(V, y)
    xs = x[1] - b / (2 * a)
    assert a < 0 and x.min() <= xs <= x.max()
    eq(f(P, per, fq), 1.0 / xs, rtol=1e-9)

    P0 = P.copy()
    f(P, per, fq)
    exact(P, P0)


# --------------------------------------------------------------- question 15
@case(15)
def t15():
    f = sol(15, "ols_hc3")
    rng = np.random.default_rng(21)

    def ref(X, y):
        X = np.asarray(X, float)
        y = np.asarray(y, float)
        xtx_inv = np.linalg.inv(X.T @ X)
        theta = xtx_inv @ (X.T @ y)
        r = y - X @ theta
        h = np.clip(np.einsum("ij,jk,ik->i", X, xtx_inv, X), 0.0, 0.99)
        w = r ** 2 / (1.0 - h) ** 2
        cov = xtx_inv @ (X.T @ (X * w[:, None])) @ xtx_inv
        return theta, cov, r, X.shape[0] - X.shape[1]

    for n, p in [(40, 3), (12, 2), (100, 6), (7, 6)]:
        X = rng.normal(size=(n, p))
        X[:, 0] = 1.0
        y = X @ rng.normal(size=p) + rng.normal(size=n)
        th, cov, res, df = f(X, y)
        rth, rcov, rres, rdf = ref(X, y)
        eq(th, rth, rtol=1e-9, atol=1e-12)
        eq(cov, rcov, rtol=1e-8, atol=1e-14)
        eq(res, rres, rtol=1e-9, atol=1e-12)
        assert df == rdf
        assert cov.shape == (p, p) and res.shape == (n,)
        eq((cov - cov.T), np.zeros((p, p)),
           atol=1e-14 * max(1.0, float(np.max(np.abs(rcov)))))

    # large noise scale: cov entries are large, so the symmetry tolerance must
    # scale with them (a fixed 1e-14 absolute band is below the rounding of
    # any correct implementation here)
    X = rng.normal(size=(30, 3))
    X[:, 0] = 1.0
    y = X @ rng.normal(size=3) + 1e3 * rng.normal(size=30)
    th, cov, res, df = f(X, y)
    rth, rcov, rres, rdf = ref(X, y)
    eq(th, rth, rtol=1e-9, atol=1e-12)
    eq(cov, rcov, rtol=1e-8, atol=1e-14)
    eq(res, rres, rtol=1e-9, atol=1e-12)
    assert df == rdf
    assert np.max(np.abs(cov)) > 1e2
    eq((cov - cov.T), np.zeros((3, 3)), atol=1e-14 * float(np.max(np.abs(cov))))

    # high leverage: the h clip at 0.99 must be applied
    x = np.array([-3.0, -1.0, 0.0, 1.0, 2.0, 50.0])
    X = np.column_stack([np.ones(6), x])
    y = np.array([0.1, -0.2, 0.0, 0.3, -0.1, 0.2])
    th, cov, res, df = f(X, y)
    rth, rcov, rres, rdf = ref(X, y)
    eq(cov, rcov, rtol=1e-10)
    h = np.einsum("ij,jk,ik->i", X, np.linalg.inv(X.T @ X), X)
    assert h.max() > 0.99
    # the unclipped HC3 covariance differs materially
    xtx_inv = np.linalg.inv(X.T @ X)
    w = res ** 2 / (1.0 - h) ** 2
    cov_unclipped = xtx_inv @ (X.T @ (X * w[:, None])) @ xtx_inv
    assert np.max(np.abs(cov_unclipped - cov)) > 1e-6

    X0, y0 = X.copy(), y.copy()
    f(X, y)
    exact(X, X0)
    exact(y, y0)


# ------------------------------------------------------------ negative tests
def neg_q2_naive(y, t, phi):
    y = np.asarray(y, float)
    n = y.size
    m = np.max(np.abs(y))
    u = y / m
    om = 1.0 - phi ** (2.0 * np.diff(t))
    s = u[0] ** 2 + np.sum((u[1:] - phi ** np.diff(t) * u[:-1]) ** 2 / om)
    return float(n * (np.log(s / n) + 2 * np.log(m)) + np.sum(np.log(om)))


def neg_q4_naive(x, knots):
    a, b, c, d = knots
    norm = (d - a) ** 2
    x = np.asarray(x, float)
    out = np.empty((x.size, 2))
    for j, u in enumerate((a, b)):
        h = np.maximum(x - u, 0.0) - (d - u) / (d - c) * np.maximum(x - c, 0.0) \
            + (c - u) / (d - c) * np.maximum(x - d, 0.0)
        out[:, j] = 6.0 * h / norm
    return out


def neg_q9_gain(y, t, var, phi, noise):
    y = np.asarray(y, float)
    t = np.asarray(t, float)
    n = y.size
    m, p = 0.0, float(var)
    mp = np.empty(n)
    pp = np.empty(n)
    mf = np.empty(n)
    pf = np.empty(n)
    lp = np.log(float(phi))
    for k in range(n):
        if k > 0:
            lg = (t[k] - t[k - 1]) * lp
            q = np.exp(lg)
            om = -np.expm1(2.0 * lg)
            m = q * m
            p = q * q * p + var * om
        mp[k], pp[k] = m, p
        s = p + noise
        gain = p / s
        m = m + gain * (y[k] - m)
        p = (1.0 - gain) ** 2 * p + gain * gain * noise
        mf[k], pf[k] = m, p
    ms, ps = mf.copy(), pf.copy()
    for k in range(n - 2, -1, -1):
        q = phi ** (t[k + 1] - t[k])
        j = q * pf[k]
        ms[k] = mf[k] + j * (ms[k + 1] - mp[k + 1])
        ps[k] = pf[k] + j * j * (ps[k + 1] - pp[k + 1])
    return ms


def neg_q9_plain_update(y, t, var, phi, noise):
    """Correct smoother gain, but the filtered covariance update is the plain
    (1 - K) * P instead of the Joseph form. With K ~ 1 the filtered variance
    inherits the rounding of 1 - K at magnitude 1 and the smoothed mean and
    variance lose accuracy far beyond the 1e-6 contract."""
    y = np.asarray(y, float)
    t = np.asarray(t, float)
    n = y.size
    m, p = 0.0, float(var)
    mp = np.empty(n)
    pp = np.empty(n)
    mf = np.empty(n)
    pf = np.empty(n)
    lp = np.log(float(phi))
    for k in range(n):
        if k > 0:
            lg = (t[k] - t[k - 1]) * lp
            q = np.exp(lg)
            om = -np.expm1(2.0 * lg)
            m = q * m
            p = q * q * p + var * om
        mp[k], pp[k] = m, p
        s = p + noise
        gain = p / s
        m = m + gain * (y[k] - m)
        p = (1.0 - gain) * p  # not Joseph form
        mf[k], pf[k] = m, p
    ms = mf.copy()
    for k in range(n - 2, -1, -1):
        q = np.exp((t[k + 1] - t[k]) * lp)
        j = q * pf[k] / pp[k + 1]
        ms[k] = mf[k] + j * (ms[k + 1] - mp[k + 1])
    return ms


def negative_tests():
    out = []

    # Q2: 1 - phi**(2*gap) and log of it lose the leading digits near 1
    y, t, phi = [1.0, -2.0, 3.0], [0, 1, 2], 0.999999995
    _, rn = dec_profile(y, t, phi)
    nn = neg_q2_naive(y, t, phi)
    err = abs(nn - float(rn))
    assert err > 1e-12 * max(1.0, abs(float(rn))), (err, nn, float(rn))
    out.append(("q02", "naive 1-phi**(2*gap) and log of it",
                f"nll absolute error {err:.3e} (tolerance 1e-12)"))

    # Q4: unclamped second derivative at huge x is pure cancellation residue
    knots = (25.0, 42.0, 52.0, 65.0)
    naive = neg_q4_naive(np.array([1e12]), knots)
    assert np.max(np.abs(naive)) > 1e-9, naive
    out.append(("q04", "unclamped RCS second derivative",
                f"value at x=1e12 is {naive.ravel()!r}, must be exactly 0"))

    # Q9: an RTS gain that forgets to normalise by the predicted variance
    y, t, var, phi, noise = [1.0, -1.0, 0.5], [0, 1, 4], 1.3, 0.7, 0.2
    rm, rp = rts_ref(y, t, var, phi, noise)
    gm = neg_q9_gain(y, t, var, phi, noise)
    rel = max(abs(a - b) / abs(b) for a, b in zip(gm, rm))
    assert rel > 1e-6, (rel, gm, rm)
    out.append(("q09", "RTS gain without dividing by P_pred",
                f"smoothed mean relative error {rel:.3e} (tolerance 1e-6)"))

    # Q9: the plain (1 - K)*P update instead of the Joseph form loses the
    # filtered variance when K ~ 1 (phi within 1e-13 of 1, tiny noise)
    y, t, var, phi, noise = [1.0, -1.0], [0, 1], 1.0, 1.0 - 1e-13, 1e-12
    rm, rp = rts_ref(y, t, var, phi, noise)
    pm = neg_q9_plain_update(y, t, var, phi, noise)
    rel = max(abs(a - b) / abs(b) for a, b in zip(pm, rm))
    assert rel > 1e-6, (rel, pm, rm)
    out.append(("q09", "plain (1 - K)*P covariance update instead of Joseph form",
                f"smoothed mean relative error {rel:.3e} (tolerance 1e-6)"))

    # Q15: skipping the leverage clip at 0.99 changes the HC3 covariance
    x = np.array([-3.0, -1.0, 0.0, 1.0, 2.0, 50.0])
    X = np.column_stack([np.ones(6), x])
    y = np.array([0.1, -0.2, 0.0, 0.3, -0.1, 0.2])
    xtx_inv = np.linalg.inv(X.T @ X)
    th = xtx_inv @ (X.T @ y)
    res = y - X @ th
    h = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    a = np.clip(h, 0, 0.99)
    b = h
    ca = xtx_inv @ (X.T @ (X * (res ** 2 / (1 - a) ** 2)[:, None])) @ xtx_inv
    cb = xtx_inv @ (X.T @ (X * (res ** 2 / (1 - b) ** 2)[:, None])) @ xtx_inv
    rel = abs(ca[1, 1] - cb[1, 1]) / abs(cb[1, 1])
    assert rel > 0.1, (ca[1, 1], cb[1, 1])
    out.append(("q15", "unclipped leverage",
                f"cov[1,1] relative difference {rel:.3f}"))

    return out


def main():
    passed, failed = 0, 0
    for i, fn in CASES:
        try:
            fn()
        except Exception:
            failed += 1
            print(f"{i:02d} FAIL")
            traceback.print_exc()
        else:
            passed += 1
            print(f"{i:02d} PASS")
    print(f"\n{passed} passed, {failed} failed")
    try:
        neg = negative_tests()
    except Exception:
        print("negative tests FAIL")
        traceback.print_exc()
        return 1
    print("negative tests (verified to fail plausible wrong implementations):")
    for qid, what, detail in neg:
        print(f"  {qid} {what}: {detail}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
