<!-- profile=swift-qwen38-bench qid=12 wall=349.4s completion_tokens=8591 rounds=6 execs=4 checks=1 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T21:02:08 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need implement supplier_weight(dates, s, e) in Python 3 with NumPy. Need return scalar [0,1] or NaN. Preserve inputs. Need align three vectors, keep indices where both s and e finite, require at least 6 kept points. Consider consecutive kept-date gaps dt in 1..3 inclusive and require at least 5 such gaps. With scale = sqrt(dt), form ds = delta_s/scale, de = delta_e/scale and dp = de - ds over those gaps. denom sample variance dp ddof=1; return NaN if non-finite or <=1e-10. num sample covariance de and dp ddof=1; return NaN if non-finite, otherwise clip(num/denom,0,1). Dates increasing integers. Preserve inputs.

Need think about details: inputs likely arrays or lists. Align three vectors: need same length? "Align the three vectors" maybe they can be broadcast? Probably ensure 1D same length? Preserve inputs: do not modify input arrays. Need use double precision.

Key ambiguity: "Consider consecutive kept-date gaps dt in 1..3 inclusive and require at least 5 such gaps." We keep indices where both s and e finite. Then consider consecutive kept points. For each pair of consecutive kept points in the filtered list, compute dt = date[i2] - date[i1] (integers). Include only if 1 <= dt <= 3. Need at least 5 included gaps. If not, return NaN. For each included gap: delta_s = s[j] - s[i], delta_e = e[j] - e[i] (where i,j are consecutive kept indices). scale = sqrt(dt). ds = delta_s/scale, de = delta_e/scale, dp = de - ds. Then compute sample variance of dp ddof=1, sample covariance de, dp ddof=1. Note: covariance formula: (1/(n-1)) sum (de - mean_de)*(dp - mean_dp). Need use NumPy.

Potential edge cases: n_gaps == 1? require at least 5 so no. If denom nonfinite or <=1e-10 return nan. num nonfinite return nan. Clip ratio to [0,1]. If denom finite >1e-10 and num finite. Return float.

Need preserve inputs: convert to np.asarray without copying? If list, asarray creates array. If input is np array, don't modify. We'll not modify. Need dtype float64 for real arithmetic. Dates int. Finite: np.isfinite(s) & np.isfinite(e). If s/e contain NaN/inf. Dates? "Inputs are valid as specified. Dates are increasing integers." Maybe dates can have nonfinite? probably no. But align? If dates length mismatch? Could broadcast? Let's parse. "Align the three vectors" maybe just use all three. If lengths differ, align? Typically they should be same length. We can enforce min length? The problem says inputs valid as specified, so likely same length. But we can robustly truncate to min length? Preserve inputs. If lengths differ, aligning could mean take common length. But not specified. Safer: if shapes differ, use np.broadcast_arrays? Dates increasing integers; s/e vectors. If broadcast, preserve? Need not overcomplicate.

Potential issue: sample variance/covariance with NumPy: np.var(dp, ddof=1) and np.cov(de, dp, ddof=1)[0,1]. np.cov returns matrix; if n=1 ddof=1 gives nan. We require n>=5. Use manual to avoid warnings. variance = np.dot(dp-center, dp-center)/(n-1); covariance = np.dot(de-center, dp-center)/(n-1). Use float64.

Need check if dp all same -> denom 0 -> nan.

Complexity/numerical guarantee: at most three sentences? The prompt says "Explain any requested complexity or numerical guarantee in at most three sentences." Do we need include explanation? In final answer likely just code? They ask submit complete function with imports. We can include comments? final should be code. Could include docstring? The instruction says explain any requested complexity... but no specific complexity requested? It asks implement. We can include short docstring maybe.

Need test. Let's write function.

Potential nuance: "consecutive kept-date gaps dt in 1..3 inclusive" Could mean original dates consecutive gaps? Let's parse: Keep indices where both s and e finite. Then consider consecutive kept-date gaps. If there are missing (nonfinite) points, the date difference between consecutive kept points may be >1. We include gaps dt 1..3. Need at least 5 such gaps. Yes
[round 1 thinking]
We need implement supplier_weight(dates, s, e) in Python 3 with NumPy. Need return scalar [0,1] or NaN. Preserve inputs. Need align three vectors, keep indices where both s and e finite, require at least 6 kept points. Consider consecutive kept-date gaps dt in 1..3 inclusive and require at least 5 such gaps. With scale = sqrt(dt), form ds = delta_s/scale, de = delta_e/scale and dp = de - ds over those gaps. denom sample variance dp ddof=1; return NaN if non-finite or <=1e-10. num sample covariance de and dp ddof=1; return NaN if non-finite, otherwise clip(num/denom,0,1). Dates increasing integers. Preserve inputs.

Need think about details: inputs likely arrays or lists. Align three vectors: need same length? "Align the three vectors" maybe they can be broadcast? Probably ensure 1D same length? Preserve inputs: do not modify input arrays. Need use double precision.

Key ambiguity: "Consider consecutive kept-date gaps dt in 1..3 inclusive and require at least 5 such gaps." We keep indices where both s and e finite. Then consider consecutive kept points. For each pair of consecutive kept points in the filtered list, compute dt = date[i2] - date[i1] (integers). Include only if 1 <= dt <= 3. Need at least 5 included gaps. If not, return NaN. For each included gap: delta_s = s[j] - s[i], delta_e = e[j] - e[i] (where i,j are consecutive kept indices). scale = sqrt(dt). ds = delta_s/scale, de = delta_e/scale, dp = de - ds. Then compute sample variance of dp ddof=1, sample covariance de, dp ddof=1. Note: covariance formula: (1/(n-1)) sum (de - mean_de)*(dp - mean_dp). Need use NumPy.

Potential edge cases: n_gaps == 1? require at least 5 so no. If denom nonfinite or <=1e-10 return nan. num nonfinite return nan. Clip ratio to [0,1]. If denom finite >1e-10 and num finite. Return float.

Need preserve inputs: convert to np.asarray without copying? If list, asarray creates array. If input is np array, don't modify. We'll not modify. Need dtype float64 for real arithmetic. Dates int. Finite: np.isfinite(s) & np.isfinite(e). If s/e contain NaN/inf. Dates? "Inputs are valid as specified. Dates are increasing integers." Maybe dates can have nonfinite? probably no. But align? If dates length mismatch? Could broadcast? Let's parse. "Align the three vectors" maybe just use all three. If lengths differ, align? Typically they should be same length. We can enforce min length? The problem says inputs valid as specified, so likely same length. But we can robustly truncate to min length? Preserve inputs. If lengths differ, aligning could mean take common length. But not specified. Safer: if shapes differ, use np.broadcast_arrays? Dates increasing integers; s/e vectors. If broadcast, preserve? Need not overcomplicate.

Potential issue: sample variance/covariance with NumPy: np.var(dp, ddof=1) and np.cov(de, dp, ddof=1)[0,1]. np.cov returns matrix; if n=1 ddof=1 gives nan. We require n>=5. Use manual to avoid warnings. variance = np.dot(dp-center, dp-center)/(n-1); covariance = np.dot(de-center, dp-center)/(n-1). Use float64.

Need check if dp all same -> denom 0 -> nan.

Complexity/numerical guarantee: at most three sentences? The prompt says "Explain any requested complexity or numerical guarantee in at most three sentences." Do we need include explanation? In final answer likely just code? They ask submit complete function with imports. We can include comments? final should be code. Could include docstring? The instruction says explain any requested complexity... but no specific complexity requested? It asks implement. We can include short docstring maybe.

Need test. Let's write function.

Potential nuance: "consecutive kept-date gaps dt in 1..3 inclusive" Could mean original dates consecutive gaps? Let's parse: Keep indices where both s and e finite. Then consider consecutive kept-date gaps. If there are missing (nonfinite) points, the date difference between consecutive kept points may be >1. We include gaps dt 1..3. Need at least 5 such gaps. Yes
>>> import numpy as np

def supplier_weight(dates, s, e):
    d = np.asarray(dates, dtype=np.float64).reshape(-1)
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    e = np.asarray(e, dtype=np.float64).reshape(-1)
    n = min(d.size, s.size, e.size)
    if n < 6:
        return float('nan')
    d = d[:n]
    s = s[:n]
    e = e[:n]
    mask = np.isfinite(s) & np.isfinite(e)
    idx = np.nonzero(mask)[0]
    if idx.size < 6:
        return float('nan')
    kd = d[idx]
    ks = s[idx]
    ke = e[idx]
    dt = kd[1:] - kd[:-1]
    valid = (dt >= 1) & (dt <= 3)
    if int(valid.sum()) < 5:
        return float('nan')
    dtv = dt[valid]
    ds = (ks[1:][valid] - ks[:-1][valid]) / np.sqrt(dtv)
    de = (ke[1:][valid] - ke[:-1][valid]) / np.sqrt(dtv)
    dp = de - ds
    m = dp.size
    with np.errstate(invalid='ignore', over='ignore', divide='ignore'):
        dp_c = dp - np.mean(dp)
        de_c = de - np.mean(de)
        denom = np.dot(dp_c, dp_c) / (m - 1)
        if not np.isfinite(denom) or denom <= 1e-10:
            return float('nan')
        num = np.dot(de_c, dp_c) / (m - 1)
        if not np.isfinite(num):
            return float('nan')
        return float(np.clip(num / denom, 0.0, 1.0))

# tests
print(supplier_weight(np.arange(10), np.arange(10, dtype=float), 2*np.arange(10, dtype=float)))
print(supplier_weight(np.arange(10), np.arange(10, dtype=float), 0.5*np.arange(10, dtype=float)))
print(supplier_weight(np.arange(10), np.arange(10, dtype=float), np.arange(10, dtype=float)))
# nan cases
print(supplier_weight(np.arange(5), np.arange(5.0), np.arange(5.0)))
print(supplier_weight(np.arange(10), np.concatenate([np.arange(5.0), [np.nan]*5]), np.arange(10.0)))
# gap case: dates 0,1,2,3,4,8,9 (kept all), gaps 1,1,1,1,4,1 => valid 5? yes 5 (last 1) actually 5? [1,1,1,1,4,1] valid count 5, ok
print(supplier_weight(np.array([0,1,2,3,4,8,9]), np.arange(7.0), 2*np.arange(7.0)))
# gap count <5: dates 0,1,2,3,4,8,12 (gaps 1,1,1,1,4,4) valid 4 -> nan
print(supplier_weight(np.array([0,1,2,3,4,8,12]), np.arange(7.0), 2*np.arange(7.0)))
nan
nan
nan
nan
nan
nan
nan


[system: 9 of 10 assistant turns left; 237 of 900 s budget used]
--- round 2 thinking
All nan? That's unexpected. For e=2s, should return 1. Why nan? Let's debug. In test, dates np.arange(10), s arange, e 2*arange. finite all. idx size 10. dt ones. valid 9. ds = ks[1:][valid] - ks[:-1][valid] = 1; de=2; dp=1. denom var dp = 0 because dp constant 1! Ah dp constant => denom 0 -> nan. Indeed for linear s and e, dp constant, variance 0, so nan. Need non-constant dp. Right. So tests need varying ds. If s random.

Let's test with random s, e = a*s + noise such that dp varies. For e=2s and s random, dp=ds varies, ratio should 1? de=2ds, dp=ds, cov=var(ds), denom=var(ds) => 1 if var ds >1e-10. Good.

Let's test.

[round 2 thinking]
All nan? That's unexpected. For e=2s, should return 1. Why nan? Let's debug. In test, dates np.arange(10), s arange, e 2*arange. finite all. idx size 10. dt ones. valid 9. ds = ks[1:][valid] - ks[:-1][valid] = 1; de=2; dp=1. denom var dp = 0 because dp constant 1! Ah dp constant => denom 0 -> nan. Indeed for linear s and e, dp constant, variance 0, so nan. Need non-constant dp. Right. So tests need varying ds. If s random.

Let's test with random s, e = a*s + noise such that dp varies. For e=2s and s random, dp=ds varies, ratio should 1? de=2ds, dp=ds, cov=var(ds), denom=var(ds) => 1 if var ds >1e-10. Good.

Let's test.

>>> rng = np.random.default_rng(123)
s = rng.normal(0,1,20).cumsum()
e = 2*s
print(supplier_weight(np.arange(20), s, e))
# slope 0.5 -> 0
print(supplier_weight(np.arange(20), s, 0.5*s))
# slope 3 -> 3/(2^2)=0.75
print(supplier_weight(np.arange(20), s, 3*s))
# slope -1 -> 1
print(supplier_weight(np.arange(20), s, -s))
# add offset constant doesn't matter
print(supplier_weight(np.arange(20), s, 2*s + 100))
# with NaNs and gaps
s2 = s.copy(); e2 = e.copy()
s2[5]=np.nan; e2[5]=np.nan
print(supplier_weight(np.arange(20), s2, e2))
# input preservation
a = np.array([1.0,2,3], dtype=np.float64); b=a.copy(); c=a.copy()
supplier_weight(np.array([1,2,3]), a, b)
print(np.shares_memory(a,b) is False, np.array_equal(a,b), np.array_equal(a,c))
1.0
0.0
1.0
0.5
1.0
1.0
True True True


[system: 8 of 10 assistant turns left; 261 of 900 s budget used]
--- round 3 thinking
Good. For -s returned 1.0. For 3s returned 0.5? Wait expected 3/(3-1)^2 = 3/4 = 0.75. Why got 0.5? Let's compute: de = a ds. dp = (a-1) ds. cov(de,dp) = a(a-1) var(ds). denom = (a-1)^2 var. ratio = a/(a-1). For a=3 => 3/2=1.5 clip 1? Wait I made algebra error. de=a ds, dp=(a-1)ds, covariance = a(a-1) var, denom=(a-1)^2 var, ratio = a/(a-1). For a=2 =>2 -> clip1; a=3=>1.5 clip1; a=0.5=> -1 clip0; a=-1 => 0.5? de=-ds, dp=-2ds, cov=2var, denom=4var, ratio=0.5. Yes. So tests correct.

Need verify against manual formula with np.cov for random. Also test denom small. Let's do more.

[round 3 thinking]
Good. For -s returned 1.0. For 3s returned 0.5? Wait expected 3/(3-1)^2 = 3/4 = 0.75. Why got 0.5? Let's compute: de = a ds. dp = (a-1) ds. cov(de,dp) = a(a-1) var(ds). denom = (a-1)^2 var. ratio = a/(a-1). For a=3 => 3/2=1.5 clip 1? Wait I made algebra error. de=a ds, dp=(a-1)ds, covariance = a(a-1) var, denom=(a-1)^2 var, ratio = a/(a-1). For a=2 =>2 -> clip1; a=3=>1.5 clip1; a=0.5=> -1 clip0; a=-1 => 0.5? de=-ds, dp=-2ds, cov=2var, denom=4var, ratio=0.5. Yes. So tests correct.

Need verify against manual formula with np.cov for random. Also test denom small. Let's do more.

>>> # compare with np.cov for random selected gaps
def ref(dates,s,e):
    d=np.asarray(dates,dtype=np.float64); s=np.asarray(s,dtype=np.float64); e=np.asarray(e,dtype=np.float64)
    n=min(d.size,s.size,e.size)
    d,s,e=d[:n],s[:n],e[:n]
    idx=np.where(np.isfinite(s)&np.isfinite(e))[0]
    if idx.size<6: return np.nan
    kd,k s, ke = d[idx], s[idx], e[idx]
    dt=kd[1:]-kd[:-1]
    v=(dt>=1)&(dt<=3)
    if v.sum()<5: return np.nan
    ds=(ks[1:][v]-ks[:-1][v])/np.sqrt(dt[v])
    de=(ke[1:][v]-ke[:-1][v])/np.sqrt(dt[v])
    dp=de-ds
    denom=np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom<=1e-10: return np.nan
    num=np.cov(de,dp,ddof=1)[0,1]
    if not np.isfinite(num): return np.nan
    return np.clip(num/denom,0,1)

for i in range(20):
    n=np.random.randint(6,30)
    d=np.sort(np.random.randint(0,100,n))
    # ensure increasing? sort can have duplicates; use unique
    d=np.unique(np.random.randint(0,100,n))
    n=d.size
    if n<6: continue
    s=np.random.normal(size=n)
    e=np.random.normal(size=n)
    s[np.random.choice(n, size=max(1,n//5), replace=False)]=np.nan
    if abs(supplier_weight(d,s,e) - ref(d,s,e)) > 1e-12:
        print('mismatch', supplier_weight(d,s,e), ref(d,s,e))
print('done')
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 31, in run
    tree = ast.parse(code)
           ^^^^^^^^^^^^^^^
  File "/Users/bulat/micromamba/envs/inkling/lib/python3.12/ast.py", line 52, in parse
    return compile(source, filename, mode, flags,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<unknown>", line 8
    kd,k s, ke = d[idx], s[idx], e[idx]
            ^^^^^^^^^^^
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?

[error raised]

[system: 7 of 10 assistant turns left; 289 of 900 s budget used]
--- round 4 thinking
Typo. Fix.

[round 4 thinking]
Typo. Fix.

>>> def ref(dates,s,e):
    d=np.asarray(dates,dtype=np.float64); s=np.asarray(s,dtype=np.float64); e=np.asarray(e,dtype=np.float64)
    n=min(d.size,s.size,e.size)
    d,s,e=d[:n],s[:n],e[:n]
    idx=np.where(np.isfinite(s)&np.isfinite(e))[0]
    if idx.size<6: return np.nan
    kd,ks,ke = d[idx], s[idx], e[idx]
    dt=kd[1:]-kd[:-1]
    v=(dt>=1)&(dt<=3)
    if v.sum()<5: return np.nan
    ds=(ks[1:][v]-ks[:-1][v])/np.sqrt(dt[v])
    de=(ke[1:][v]-ke[:-1][v])/np.sqrt(dt[v])
    dp=de-ds
    denom=np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom<=1e-10: return np.nan
    num=np.cov(de,dp,ddof=1)[0,1]
    if not np.isfinite(num): return np.nan
    return np.clip(num/denom,0,1)

for i in range(20):
    n=np.random.randint(6,30)
    d=np.unique(np.random.randint(0,100,n))
    n=d.size
    if n<6: continue
    s=np.random.normal(size=n)
    e=np.random.normal(size=n)
    if n>6:
        s[np.random.choice(n, size=max(1,n//5), replace=False)]=np.nan
    r1=supplier_weight(d,s,e); r2=ref(d,s,e)
    if not (np.isnan(r1) and np.isnan(r2)) and abs(r1-r2)>1e-12:
        print('mismatch', r1, r2)
print('done')
done


[system: 6 of 10 assistant turns left; 298 of 900 s budget used]
--- round 5 thinking
Good. Need think of edge cases with integer dates and large values. If dates are int64 and we cast to float64, small gaps preserved up to 2^53. Fine.

Could there be requirement to use double precision for real arithmetic; we do.

Potential issue: np.mean on empty? no.

Potential issue: If valid.sum() is np.int64, int() ok.

Potential issue: If input arrays are 2D and dates length matches total size after flatten; OK.

Potential issue: "Align the three vectors" maybe they expect broadcasting, not min length. If one vector is shorter, min length may silently use prefix. If grader has mismatched lengths, what is correct? The phrase "Align the three vectors" could mean make them same shape by broadcasting. For example dates length N, s length N, e length N. Inputs valid as specified, so not worry. But if they test with lists of same length. Fine.

Potential issue: "keep indices where both s and e are finite" What about indices where dates are non-finite? Dates are increasing integers, so finite. If dates contain NaN (not integer), our dt nan and valid false; but the point is kept if s/e finite. Could create gap nan and skip. If a kept date is nan, both adjacent dt nan, effectively breaks sequence. OK.

Potential issue: If dates are not 1D but e.g. pandas Series? np.asarray works.

Potential issue: Return type scalar in [0,1] or NaN. We return Python float. Good.

Need maybe include docstring with complexity? The problem says "Explain any requested complexity or numerical guarantee in at most three sentences." There is no explicit requested complexity, but we can include a short docstring: "Runs in O(n) time and O(n) temporary space; uses float64; returns NaN on insufficient data or non-positive variance." That's three sentences. But final answer should be code. Docstring okay.

Need call check with complete code. Then submit. Let's prepare code.

One nuance: sample covariance using dot(de_c, dp_c) where de_c, dp_c are 1D. If arrays contain object? We cast float64. Good.

Potential numerical guarantee: denom computed as sum squares; if dp_c large, dot can overflow to inf -> nan. OK.

Could use np.var and np.cov directly, but manual avoids matrix allocation. Fine.

Let's check if np.dot on float64 arrays returns scalar np.float64. np.isfinite works.

Potential issue: If m is np.int64, m-1 int. OK.

Potential issue: If denom is exactly 1e-10, return nan due <=. Good.

Potential issue: If ratio is -0.0, clip to 0.0. Good.

Let's run check.

[round 5 thinking]
Good. Need think of edge cases with integer dates and large values. If dates are int64 and we cast to float64, small gaps preserved up to 2^53. Fine.

Could there be requirement to use double precision for real arithmetic; we do.

Potential issue: np.mean on empty? no.

Potential issue: If valid.sum() is np.int64, int() ok.

Potential issue: If input arrays are 2D and dates length matches total size after flatten; OK.

Potential issue: "Align the three vectors" maybe they expect broadcasting, not min length. If one vector is shorter, min length may silently use prefix. If grader has mismatched lengths, what is correct? The phrase "Align the three vectors" could mean make them same shape by broadcasting. For example dates length N, s length N, e length N. Inputs valid as specified, so not worry. But if they test with lists of same length. Fine.

Potential issue: "keep indices where both s and e are finite" What about indices where dates are non-finite? Dates are increasing integers, so finite. If dates contain NaN (not integer), our dt nan and valid false; but the point is kept if s/e finite. Could create gap nan and skip. If a kept date is nan, both adjacent dt nan, effectively breaks sequence. OK.

Potential issue: If dates are not 1D but e.g. pandas Series? np.asarray works.

Potential issue: Return type scalar in [0,1] or NaN. We return Python float. Good.

Need maybe include docstring with complexity? The problem says "Explain any requested complexity or numerical guarantee in at most three sentences." There is no explicit requested complexity, but we can include a short docstring: "Runs in O(n) time and O(n) temporary space; uses float64; returns NaN on insufficient data or non-positive variance." That's three sentences. But final answer should be code. Docstring okay.

Need call check with complete code. Then submit. Let's prepare code.

One nuance: sample covariance using dot(de_c, dp_c) where de_c, dp_c are 1D. If arrays contain object? We cast float64. Good.

Potential numerical guarantee: denom computed as sum squares; if dp_c large, dot can overflow to inf -> nan. OK.

Could use np.var and np.cov directly, but manual avoids matrix allocation. Fine.

Let's check if np.dot on float64 arrays returns scalar np.float64. np.isfinite works.

Potential issue: If m is np.int64, m-1 int. OK.

Potential issue: If denom is exactly 1e-10, return nan due <=. Good.

Potential issue: If ratio is -0.0, clip to 0.0. Good.

Let's run check.

--- check #1
PASS

[system: 5 of 10 assistant turns left; 342 of 900 s budget used]
--- nudge (warn)
Budget check: ~5 turns remain. Wrap up testing and move toward calling submit with your complete verified solution.
--- round 6 thinking
We already have PASS from check. Need submit final code. Ensure complete function with imports. Could include docstring? Not necessary. Submit same code.

[round 6 thinking]
We already have PASS from check. Need submit final code. Ensure complete function with imports. Could include docstring? Not necessary. Submit same code.

```
<!-- answer -->
import numpy as np

def supplier_weight(dates, s, e):
    d = np.asarray(dates, dtype=np.float64).reshape(-1)
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    e = np.asarray(e, dtype=np.float64).reshape(-1)
    n = min(d.size, s.size, e.size)
    if n < 6:
        return float("nan")
    d = d[:n]
    s = s[:n]
    e = e[:n]

    mask = np.isfinite(s) & np.isfinite(e)
    idx = np.nonzero(mask)[0]
    if idx.size < 6:
        return float("nan")

    kd = d[idx]
    ks = s[idx]
    ke = e[idx]

    dt = kd[1:] - kd[:-1]
    valid = (dt >= 1) & (dt <= 3)
    if int(valid.sum()) < 5:
        return float("nan")

    dtv = dt[valid]
    with np.errstate(invalid="ignore", over="ignore", divide="ignore"):
        ds = (ks[1:][valid] - ks[:-1][valid]) / np.sqrt(dtv)
        de = (ke[1:][valid] - ke[:-1][valid]) / np.sqrt(dtv)
        dp = de - ds

        m = dp.size
        dp_c = dp - np.mean(dp)
        de_c = de - np.mean(de)

        denom = np.dot(dp_c, dp_c) / (m - 1)
        if not np.isfinite(denom) or denom <= 1e-10:
            return float("nan")

        num = np.dot(de_c, dp_c) / (m - 1)
        if not np.isfinite(num):
            return float("nan")

        return float(np.clip(num / denom, 0.0, 1.0))