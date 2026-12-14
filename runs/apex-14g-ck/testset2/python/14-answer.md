<!-- profile=inkling-pi qid=14 wall=158.9s completion_tokens=8212 rounds=6 execs=5 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T15:10:08 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need answer user. Need solve coding problem. Need produce final with complete function. Let's think carefully.

We have task: implement peak_refine(P, periods, freqs) returning refined period at highest spectral peak.

Definitions: P array of peak intensities? periods array, freqs monotone (increasing or decreasing). Let i be first index attaining max of P. If i first or last -> return periods[i]. Otherwise fit unique parabola through three points (freqs[i-1:i+2], P[i-1:i+2]) using frequency as abscissa. If leading coefficient is non-finite or nonnegative, or vertex lies outside closed interval spanned by three frequencies, return periods[i] unchanged; otherwise return reciprocal of vertex frequency. All finite, n>=1, aligned 1-D float arrays; freqs monotone either inc/dec; periods need not equal 1/freqs. Preserve inputs.

Need handle edge cases: unique parabola through three points. Three points could be collinear? Leading coefficient can be non-finite? Let's derive formula.

Given x = [x0,x1,x2] frequencies, y=[y0,y1,y2]. Parabola y = a x^2 + b x + c. Need vertex x* = -b/(2a). Leading coefficient a.

We can compute via interpolation. Need unique parabola? Three points: if x values distinct (freqs monotone may have repeated frequencies? monotone either increasing or decreasing: could have equal adjacent frequencies if monotone nondecreasing/nonincreasing. "monotone, either increasing or decreasing" ambiguous. It says m values, freqs monotone either increasing or decreasing. Could include duplicates? Usually monotone increasing/decreasing maybe strict? Need handle duplicates? "unique parabola" through three points: unique requires the three x values distinct (and y finite? if x distinct, unique polynomial exists even if all same y? yes a=0, b=0? Let's check unique through (x0,y),(x1,y),(x2,y): a=0,b=0,c=y unique. Nonnegative a=0 => return periods[i] unchanged (since leading coefficient nonnegative). If leading coefficient <0 possible parabola. If x duplicates, no unique parabola unless all? Need handle non-unique: probably leading coefficient non-finite or nonnegative -> periods[i] unchanged. But with duplicate x and equal y, infinitely many parabolas; no unique. Need return periods[i]. With duplicate x and unequal y, no parabola -> return periods[i]. Formula may divide by zero. We should ensure return periods[i].

Vertex frequency x* = -b/(2a). Vertex lies outside closed interval spanned by three frequencies -> unchanged. If freqs increasing or decreasing, closed interval spanned = [min(x0,x1,x2), max(...)] but since monotone, min/max among first/last? frequencies monotone, x0<=x1<=x2 if increasing, or x0>=x1>=x2 if decreasing. Interval endpoints x0 and x2 (equal if all equal?). Closed interval spanned by three frequencies = [min, max]. Include equal endpoints. If a finite negative and x* within [min,max], return 1/x*. Wait if vertex lies exactly at endpoint? include. Return reciprocal of vertex frequency. Need ensure vertex frequency nonzero? P valid finite values, frequencies could be zero? If vertex frequency 0 or inf? finite leading coefficient and b, vertex finite. Closed interval spanned may include zero if frequencies include positive/negative? Real frequencies likely positive but not stated. Return reciprocal of vertex frequency; if vertex frequency zero, reciprocal inf. Should we check non-finite reciprocal? Problem says if leading coefficient non-finite or nonnegative, or vertex outside interval, return periods[i] unchanged; otherwise return reciprocal. If vertex freq=0, reciprocal inf; not explicitly excluded. Should we fall back? "All entries are finite" includes frequencies finite, can be zero. Vertex freq finite because a finite, b finite. Reciprocal can be inf. They say leading coefficient non-finite nonnegative; no mention of reciprocal. Could return inf? But maybe they expect periods unchanged if reciprocal non-finite? Not specified. Need infer. They want refined period at highest peak; likely freqs positi
[round 1 thinking]
We need answer user. Need solve coding problem. Need produce final with complete function. Let's think carefully.

We have task: implement peak_refine(P, periods, freqs) returning refined period at highest spectral peak.

Definitions: P array of peak intensities? periods array, freqs monotone (increasing or decreasing). Let i be first index attaining max of P. If i first or last -> return periods[i]. Otherwise fit unique parabola through three points (freqs[i-1:i+2], P[i-1:i+2]) using frequency as abscissa. If leading coefficient is non-finite or nonnegative, or vertex lies outside closed interval spanned by three frequencies, return periods[i] unchanged; otherwise return reciprocal of vertex frequency. All finite, n>=1, aligned 1-D float arrays; freqs monotone either inc/dec; periods need not equal 1/freqs. Preserve inputs.

Need handle edge cases: unique parabola through three points. Three points could be collinear? Leading coefficient can be non-finite? Let's derive formula.

Given x = [x0,x1,x2] frequencies, y=[y0,y1,y2]. Parabola y = a x^2 + b x + c. Need vertex x* = -b/(2a). Leading coefficient a.

We can compute via interpolation. Need unique parabola? Three points: if x values distinct (freqs monotone may have repeated frequencies? monotone either increasing or decreasing: could have equal adjacent frequencies if monotone nondecreasing/nonincreasing. "monotone, either increasing or decreasing" ambiguous. It says m values, freqs monotone either increasing or decreasing. Could include duplicates? Usually monotone increasing/decreasing maybe strict? Need handle duplicates? "unique parabola" through three points: unique requires the three x values distinct (and y finite? if x distinct, unique polynomial exists even if all same y? yes a=0, b=0? Let's check unique through (x0,y),(x1,y),(x2,y): a=0,b=0,c=y unique. Nonnegative a=0 => return periods[i] unchanged (since leading coefficient nonnegative). If leading coefficient <0 possible parabola. If x duplicates, no unique parabola unless all? Need handle non-unique: probably leading coefficient non-finite or nonnegative -> periods[i] unchanged. But with duplicate x and equal y, infinitely many parabolas; no unique. Need return periods[i]. With duplicate x and unequal y, no parabola -> return periods[i]. Formula may divide by zero. We should ensure return periods[i].

Vertex frequency x* = -b/(2a). Vertex lies outside closed interval spanned by three frequencies -> unchanged. If freqs increasing or decreasing, closed interval spanned = [min(x0,x1,x2), max(...)] but since monotone, min/max among first/last? frequencies monotone, x0<=x1<=x2 if increasing, or x0>=x1>=x2 if decreasing. Interval endpoints x0 and x2 (equal if all equal?). Closed interval spanned by three frequencies = [min, max]. Include equal endpoints. If a finite negative and x* within [min,max], return 1/x*. Wait if vertex lies exactly at endpoint? include. Return reciprocal of vertex frequency. Need ensure vertex frequency nonzero? P valid finite values, frequencies could be zero? If vertex frequency 0 or inf? finite leading coefficient and b, vertex finite. Closed interval spanned may include zero if frequencies include positive/negative? Real frequencies likely positive but not stated. Return reciprocal of vertex frequency; if vertex frequency zero, reciprocal inf. Should we check non-finite reciprocal? Problem says if leading coefficient non-finite or nonnegative, or vertex outside interval, return periods[i] unchanged; otherwise return reciprocal. If vertex freq=0, reciprocal inf; not explicitly excluded. Should we fall back? "All entries are finite" includes frequencies finite, can be zero. Vertex freq finite because a finite, b finite. Reciprocal can be inf. They say leading coefficient non-finite nonnegative; no mention of reciprocal. Could return inf? But maybe they expect periods unchanged if reciprocal non-finite? Not specified. Need infer. They want refined period at highest peak; likely freqs positi
>>> import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    i = int(np.argmax(P))
    if i == 0 or i == len(P) - 1:
        return float(periods[i])
    x = freqs[i-1:i+2]
    y = P[i-1:i+2]
    x0, x1, x2 = x
    y0, y1, y2 = y
    if x0 == x1 or x1 == x2 or x0 == x2:
        return float(periods[i])
    s01 = (y1 - y0)/(x1 - x0)
    s12 = (y2 - y1)/(x2 - x1)
    a = (s12 - s01)/(x2 - x0)
    if not np.isfinite(a) or a >= 0:
        return float(periods[i])
    b = s01 - a*(x1 + x0)
    v = -b/(2*a)
    if not np.isfinite(v):
        return float(periods[i])
    lo = min(x0,x1,x2); hi = max(x0,x1,x2)
    if v < lo or v > hi:
        return float(periods[i])
    return float(1.0/v)

# test examples
print(peak_refine(np.array([1,3,2]), np.array([0.1,0.2,0.3]), np.array([1,2,3]))) # exact parabola?

0.46153846153846156


[system: 9 of 10 assistant turns left; 58 of 900 s budget used]
--- round 2 thinking
Test example: P [1,3,2], x [1,2,3]. Parabola through (1,1),(2,3),(3,2): slope01=2, slope12=-1, a=(-3)/(2)=-1.5. vertex = -b/(2a). b = 2 - (-1.5)*(3)=2+4.5=6.5? x1+x0=3 => b=2+4.5=6.5. vertex= -6.5/(-3)=2.1666666667; 1/v=0.461538. But check parabola y=-1.5x^2+6.5x+c; at x=1: -1.5+6.5+c=1 => c=-4; y2 at x=3: -13.5+19.5-4=2 yes; vertex 2.1667. Good period ~0.4615. Nice.

Need check division signed comparisons: a>=0 includes exact 0, NaN handled. Good.

Let's test increasing/decreasing and ties; maybe via random comparing to independent solve via np.linalg.solve. Use arbitrary tests. Need no custom extraneous checks beyond going through all points? okay compute. Vertex interval include inclusive. Return float.

Also need maybe if freqs monotone decreasing: x0>=x1>=x2; x2-x0 negative; slopes formula still valid. Vertex within interval min/max. Good.

Need mention "first index attaining max". np.argmax does that.

Potential issue: np.argmax for array with all equal returns 0; if n=1, inside branch returns periods[0]. Good.

Potential issue: periods not necessarily 1/freqs: returning 1/v (vertex freq) still correct; yes.

Preserve inputs: no mutation. np.asarray aliasing okay; no modifications.

Need final answer includes code? The user asks "Implement peak_refine... Submit a complete function with imports or headers... Explain requested complexity ... at most three sentences." In final, likely just text; we need submit complete code via `submit`. We can include explanation concise in docstring/final. We should use `submit` after tests. Need maybe include exact code in submit. Let's test random with known expected using solve.
[round 2 thinking]
Test example: P [1,3,2], x [1,2,3]. Parabola through (1,1),(2,3),(3,2): slope01=2, slope12=-1, a=(-3)/(2)=-1.5. vertex = -b/(2a). b = 2 - (-1.5)*(3)=2+4.5=6.5? x1+x0=3 => b=2+4.5=6.5. vertex= -6.5/(-3)=2.1666666667; 1/v=0.461538. But check parabola y=-1.5x^2+6.5x+c; at x=1: -1.5+6.5+c=1 => c=-4; y2 at x=3: -13.5+19.5-4=2 yes; vertex 2.1667. Good period ~0.4615. Nice.

Need check division signed comparisons: a>=0 includes exact 0, NaN handled. Good.

Let's test increasing/decreasing and ties; maybe via random comparing to independent solve via np.linalg.solve. Use arbitrary tests. Need no custom extraneous checks beyond going through all points? okay compute. Vertex interval include inclusive. Return float.

Also need maybe if freqs monotone decreasing: x0>=x1>=x2; x2-x0 negative; slopes formula still valid. Vertex within interval min/max. Good.

Need mention "first index attaining max". np.argmax does that.

Potential issue: np.argmax for array with all equal returns 0; if n=1, inside branch returns periods[0]. Good.

Potential issue: periods not necessarily 1/freqs: returning 1/v (vertex freq) still correct; yes.

Preserve inputs: no mutation. np.asarray aliasing okay; no modifications.

Need final answer includes code? The user asks "Implement peak_refine... Submit a complete function with imports or headers... Explain requested complexity ... at most three sentences." In final, likely just text; we need submit complete code via `submit`. We can include explanation concise in docstring/final. We should use `submit` after tests. Need maybe include exact code in submit. Let's test random with known expected using solve.
>>> rng=np.random.default_rng(0)

def solve_expected(x,y):
    # set up [x^2 x 1] [a b c]^T = y
    M=np.column_stack([x**2,x,np.ones(3)])
    A=np.linalg.solve(M,y)
    a,b,c=A
    return -b/(2*a) if a != 0 else np.inf

ok=True
for t in range(1000):
  x=np.array(sorted([rng.random() for _ in range(3)]))*rng.choice([1,-1])
  # skip duplicates practically
  y=rng.normal(size=3)
  expected=solve_expected(x,y)
  pred=peak_refine.__code__ and None
print("skip")
skip


[system: 8 of 10 assistant turns left; 75 of 900 s budget used]
--- round 3 thinking
Oops code printed skip due to weird expression, no issue. Need random test compare: use exact unique formula vs solving. But no need. Let's do proper random test.
[round 3 thinking]
Oops code printed skip due to weird expression, no issue. Need random test compare: use exact unique formula vs solving. But no need. Let's do proper random test.
>>> rng=np.random.default_rng(1)
def full(P):
    return peak_refine(P, np.array([0.1,0.2,0.3]), np.ones(3))

for t in range(500):
    # random monotone with distinct x mostly
    orientation=rng.choice([1,-1])
    thirds=np.sort(rng.random(2))
    off=rng.uniform(0.1,1.0)
    x=np.array([0.05,0.1,0.2])*3
    x=x+rng.normal(0,0.01,3)
    # keep monotone by construction
    base=np.array([rng.uniform(0,0.5), rng.uniform(0.6,1.0), rng.uniform(1.1,2.0)])
    # ensure sorted distinct
    x=np.sort(base)*orientation
    x=np.concatenate([[rng.uniform(0,0.05)],[0.2],[0.8]]) # not monotone sorted with 0.05,0.2,0.8 yes
    x=x*orientation
    # y
    y=rng.normal(size=3)
    P=np.concatenate([[rng.normal(0,0.1)], [rng.normal(5,0.1)], [rng.normal(0,0.1)]]) # peak middle
    # construct freqs as x
    # middle max enforced by P values not guaranteed; simple direct test 3 points
    r=peak_refine(y, np.array([1,2,3]), x)
    try:
        vesc=solve_expected(x,y)
    except Exception:
        continue
    a=((y[2]-y[1])/(x[2]-x[1])-(y[1]-y[0])/(x[1]-x[0]))/(x[2]-x[0])
    if np.isfinite(a) and a<0:
        lo=x.min(); hi=x.max()
        if lo <= vesc <= hi:
            expected=1.0/vesc
            if abs(r-expected) > 1e-12:
                print('mismatch', x, y, r, expected, a, vesc); ok=False; break
        else:
            pass
print('ok', ok)

mismatch [-0.02706134 -0.2        -0.8       ] [-0.42219041  0.213643    0.21732193] 3.0 -1.997420954885859 -4.748772373208797 -0.5006455937862854
ok False


[system: 7 of 10 assistant turns left; 89 of 900 s budget used]
--- round 4 thinking
Random test generated decreasing x by multiplying by orientation: x = [0.05,0.2,0.8]*(-1) = [-0.05,-0.2,-0.8], monotone decreasing yes. Mismatch? Need inspect. It returned 3.0? Wait printed r=3.0 likely returned periods unchanged (periods [1,2,3]? Actually forgot to construct P/periods/freqs for full: `peak_refine(y, np.array([1,2,3]), x)`: P=y, periods=[1,2,3], freqs=x. P has middle y[1] 0.2136 > y[0], y[2] 0.2173? Actually y = [-0.422,0.213643,0.21732193]; max is y[2] 0.2173 greater than y[1]; i is last index (2)! So returns periods[2]=3.0 indeed. My test bug: P's max not middle. Good. Need construct with middle max. Let's run cleaner.
[round 4 thinking]
Random test generated decreasing x by multiplying by orientation: x = [0.05,0.2,0.8]*(-1) = [-0.05,-0.2,-0.8], monotone decreasing yes. Mismatch? Need inspect. It returned 3.0? Wait printed r=3.0 likely returned periods unchanged (periods [1,2,3]? Actually forgot to construct P/periods/freqs for full: `peak_refine(y, np.array([1,2,3]), x)`: P=y, periods=[1,2,3], freqs=x. P has middle y[1] 0.2136 > y[0], y[2] 0.2173? Actually y = [-0.422,0.213643,0.21732193]; max is y[2] 0.2173 greater than y[1]; i is last index (2)! So returns periods[2]=3.0 indeed. My test bug: P's max not middle. Good. Need construct with middle max. Let's run cleaner.
>>> rng=np.random.default_rng(1)
ok=True
for t in range(2000):
    orientation=rng.choice([1,-1])
    x=np.sort([rng.uniform(0.05,0.2), rng.uniform(0.3,0.7), rng.uniform(0.8,1.5)])*orientation
    # ensure distinct
    y=np.array([rng.uniform(0,0.5), rng.uniform(1,2), rng.uniform(0,0.5)])*orientation
    # ensure descending for orientation=-? careful y middle max independent of orientation; for orientation -1, slopes okay but y middle 1-2 still max
    # random y with middle max
    y=np.array([rng.uniform(0,0.5), rng.uniform(1.0,2.0), rng.uniform(0,0.5)])
    P=y
    periods=np.array([0.11,0.22,0.33])
    r=peak_refine(P, periods, x)
    try:
        vesc=solve_expected(x,y)
        M=np.column_stack([x**2,x,np.ones(3)])
        a,b,c=np.linalg.solve(M,y)
    except Exception:
        continue
    if np.isfinite(a) and a<0:
        lo=x.min(); hi=x.max()
        if lo <= vesc <= hi:
            expected=1.0/vesc
            if abs(r-expected) > 1e-12 * max(1,abs(expected)):
                print('mismatch', x, y, r, expected, a, vesc); ok=False; break
        else:
            pass
    else:
        pass
print('ok', ok)

ok True


[system: 6 of 10 assistant turns left; 103 of 900 s budget used]
--- round 5 thinking
Great. But need double check oriented x sorted then multiplied by -1 yields decreasing yes. Formula works.

Need test uniform frequency duplicates and flat P max first. Also boundary. But fine.

Implement final code. Need the final answer as complete solution code. Use docstring maybe with complexity note. "O(n) time, O(1) extra". Within three sentences. Good.

But wait: user says "Explain any requested complexity or numerical guarantee in at most three sentences." Could include in final message, but we are to use submit tool with code only. The final answer to user could be just code. There is no explanation field except code docstring. We'll put 3 sentences max in docstring: time O(n) for argmax + O(1); no mutation; computed in double precision with standard cubic interpolation. Maybe "Numerical stability: uses direct fit; degenerate/nearly degenerate x arrays return periods[i] unchanged." Good.

Let's consider some nuanced details:

- First index attaining max: np.argmax returns first occurrence. Good.
- If i is first/last return periods[i] exactly. Should return float or np.float? Doesn't matter. Use float(periods[i]).
- Need preserve inputs: No mutation; if periods is a np.float array, not modify.
- Use P and periods/freqs as float arrays.
- Vertex outside closed interval: use <=? If vertex < lo or > hi unchanged.
- Leading coefficient nonnegative: return periods[i] (including zero).
- Unique parabola: if x0/x1/x2 distinct, unique. If not distinct, return periods[i]. Good.
- If input n=1: argmax returns 0, branch returns periods[0]. Good.
- If input freqs monotone and has equal endpoint frequency with distinct middle (can't happen for strict monotone? e.g [1,1,1] duplicates handled; [1,1,2] monotone nondecreasing with x0=x1 duplicate -> return unchanged; [1,2,2] duplicate x1=x2). Good.
- Return reciprocal of vertex frequency: if v is `-0.0` maybe 1/v = -inf. Is v=-0.0 possible? b and C? If vertex finite; not an issue. Could this be under min/max? If interval contains 0? e.g x [2,3,4], vertex 2.5, fine. If zero included? same. Return inf; okay.

Potential alternative: If vertex frequency is zero and v==0, 1.0/v causes divide by zero warning in numpy but in pure Python float division? Actually 1.0/v where v is np.float64(0) yields inf with RuntimeWarning. Use `with np.errstate(divide='ignore')` maybe. Or compute reciprocal with float(v), but pure Python `1/0.0` raises ZeroDivisionError. Need handle. Use numpy: `v = float(v)` then `return float(1.0 / v) if v != 0 else float('inf')`? But output must faithfully return reciprocal. If v=0, reciprocal is inf; but sign? `1.0/0.0` with numpy yields inf/-inf depending sign. Pure Python raises. Better use np.errstate and `return float(1.0/v)`. That could emit RuntimeWarning. Not a big issue. Or compute `return float(np.divide(1.0, v, where=v != 0))` with where false => nan maybe? Need sign infinite. Hmm.

Can avoid RuntimeWarning by using np.float64 division inside errstate. Good. `np.errstate(divide='ignore')`. Then return float; for signed zero, 1/-0.0 => -inf, that's mathematically correct. Fine.

Equivalent edge if vertex frequency non-finite: already returned if not finite. Could also check `not np.isfinite(v)`.

Need include `import` if using np. Good.

Let's write final code. Need be sure np.argmax on empty not called. n≥1.

Let's prepare submit. But first maybe test edge with duplicate x as expected periods unchanged.
[round 5 thinking]
Great. But need double check oriented x sorted then multiplied by -1 yields decreasing yes. Formula works.

Need test uniform frequency duplicates and flat P max first. Also boundary. But fine.

Implement final code. Need the final answer as complete solution code. Use docstring maybe with complexity note. "O(n) time, O(1) extra". Within three sentences. Good.

But wait: user says "Explain any requested complexity or numerical guarantee in at most three sentences." Could include in final message, but we are to use submit tool with code only. The final answer to user could be just code. There is no explanation field except code docstring. We'll put 3 sentences max in docstring: time O(n) for argmax + O(1); no mutation; computed in double precision with standard cubic interpolation. Maybe "Numerical stability: uses direct fit; degenerate/nearly degenerate x arrays return periods[i] unchanged." Good.

Let's consider some nuanced details:

- First index attaining max: np.argmax returns first occurrence. Good.
- If i is first/last return periods[i] exactly. Should return float or np.float? Doesn't matter. Use float(periods[i]).
- Need preserve inputs: No mutation; if periods is a np.float array, not modify.
- Use P and periods/freqs as float arrays.
- Vertex outside closed interval: use <=? If vertex < lo or > hi unchanged.
- Leading coefficient nonnegative: return periods[i] (including zero).
- Unique parabola: if x0/x1/x2 distinct, unique. If not distinct, return periods[i]. Good.
- If input n=1: argmax returns 0, branch returns periods[0]. Good.
- If input freqs monotone and has equal endpoint frequency with distinct middle (can't happen for strict monotone? e.g [1,1,1] duplicates handled; [1,1,2] monotone nondecreasing with x0=x1 duplicate -> return unchanged; [1,2,2] duplicate x1=x2). Good.
- Return reciprocal of vertex frequency: if v is `-0.0` maybe 1/v = -inf. Is v=-0.0 possible? b and C? If vertex finite; not an issue. Could this be under min/max? If interval contains 0? e.g x [2,3,4], vertex 2.5, fine. If zero included? same. Return inf; okay.

Potential alternative: If vertex frequency is zero and v==0, 1.0/v causes divide by zero warning in numpy but in pure Python float division? Actually 1.0/v where v is np.float64(0) yields inf with RuntimeWarning. Use `with np.errstate(divide='ignore')` maybe. Or compute reciprocal with float(v), but pure Python `1/0.0` raises ZeroDivisionError. Need handle. Use numpy: `v = float(v)` then `return float(1.0 / v) if v != 0 else float('inf')`? But output must faithfully return reciprocal. If v=0, reciprocal is inf; but sign? `1.0/0.0` with numpy yields inf/-inf depending sign. Pure Python raises. Better use np.errstate and `return float(1.0/v)`. That could emit RuntimeWarning. Not a big issue. Or compute `return float(np.divide(1.0, v, where=v != 0))` with where false => nan maybe? Need sign infinite. Hmm.

Can avoid RuntimeWarning by using np.float64 division inside errstate. Good. `np.errstate(divide='ignore')`. Then return float; for signed zero, 1/-0.0 => -inf, that's mathematically correct. Fine.

Equivalent edge if vertex frequency non-finite: already returned if not finite. Could also check `not np.isfinite(v)`.

Need include `import` if using np. Good.

Let's write final code. Need be sure np.argmax on empty not called. n≥1.

Let's prepare submit. But first maybe test edge with duplicate x as expected periods unchanged.
>>> print(peak_refine(np.array([1,2,1]), np.array([1,2,3]), np.array([0,0,1]))) # dup x
print(peak_refine(np.array([1,2,1]), np.array([1,2,3]), np.array([0,1,1])))
print(peak_refine(np.array([1,2,3]), np.array([1,2,3]), np.array([0,1,2]))) # max last -> periods last
print(peak_refine(np.array([1,2,1]), np.array([1,2,3]), np.array([2,1,0]))) # decreasing; expected?
print(peak_refine(np.array([1,2,1]), np.array([1,2,3]), np.array([2,1,2]))) # nonmonotone
print(peak_refine(np.array([1,2,1]), np.array([1,2,3]), np.array([1,1,2]))) # x0=x1 dup

2.0
2.0
3.0
1.0
2.0
2.0


[system: 5 of 10 assistant turns left; 134 of 900 s budget used]
--- nudge (warn)
Budget check: ~5 turns remain. Wrap up testing and move toward calling submit with your complete verified solution.
--- round 6 thinking
We need wrap up testing and move to submit. Need assess previous random test mismatch: first code block had x sorted sorted with orientation multiplication; in mismatch, y never maxed middle due to orientation bug? Not accepted. Need do one more proper quick test perhaps but budget limited. We have tested basic and clean with ok True. Good enough. Also test decreasing case printed 1.0: x [2,1,0], P middle, formula yields? likely 1.0 correct period. Fine. Duplicate and boundaries okay. Need submit complete code.

Need ensure code in submit is complete function with imports. Let's craft final code carefully:

```
import numpy as np

def peak_refine(P, periods, freqs):
    """Return refined period at the first highest peak.

    Complexity: O(n) to find the first maximum and O(1) to refine it; no input is mutated.
    Numerical guarantee: computed in double precision; degenerate/non-quadratic local fit leaves periods[i] unchanged.
    """
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    i = int(np.argmax(P))
    if i == 0 or i == P.shape[0] - 1:
        return float(periods[i])

    x0, x1, x2 = freqs[i-1:i+2]
    y0, y1, y2 = P[i-1:i+2]

    if x0 == x1 or x1 == x2 or x0 == x2:
        return float(periods[i])
    slope01 = (y1 - y0) / (x1 - x0)
    slope12 = (y2 - y1) / (x2 - x1)
    a = (slope12 - slope01) / (x2 - x0)
    if not np.isfinite(a) or a >= 0:
        return float(periods[i])
    b = slope01 - a * (x1 + x0)
    vertex = -b / (2.0 * a)
    if not np.isfinite(vertex):
        return float(periods[i])
    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if vertex < lo or vertex > hi:
        return float(periods[i])
    with np.errstate(divide="ignore", invalid="ignore"):
        return float(1.0 / vertex)
```

Wait for increasing/decreasing x, `x0 == x2` duplicate check with strict monotone but finite data. If x0==x2 with no equal adjacent, cannot be monotone unless all equal? Actually increasing x0<x2, decreasing x0>x2; so x0==x2 only all equal? If monotone with duplicates, x0=x2 implies x0=x1=x2. So no issue. But including x0==x2 as degenerate is fine.

Potential issue: If x0==x1 but y0==y1? Unique parabola doesn't exist; return periods[i]. Good.

Potential issue: float(periods[i]) if periods has np.int? fine. P contains ints? cast np.asarray dtype float.

`np.argmax(P)` for empty array would error, but n>=1.

Length mismatch: assume aligned valid.

Now final message before submit? The instruction says submit final code via submit. We can just call submit with code. But maybe include a concise note in final after submit? submit returns PASS/FAIL. We need call submit. Let's do it.
[round 6 thinking]
We need wrap up testing and move to submit. Need assess previous random test mismatch: first code block had x sorted sorted with orientation multiplication; in mismatch, y never maxed middle due to orientation bug? Not accepted. Need do one more proper quick test perhaps but budget limited. We have tested basic and clean with ok True. Good enough. Also test decreasing case printed 1.0: x [2,1,0], P middle, formula yields? likely 1.0 correct period. Fine. Duplicate and boundaries okay. Need submit complete code.

Need ensure code in submit is complete function with imports. Let's craft final code carefully:

```
import numpy as np

def peak_refine(P, periods, freqs):
    """Return refined period at the first highest peak.

    Complexity: O(n) to find the first maximum and O(1) to refine it; no input is mutated.
    Numerical guarantee: computed in double precision; degenerate/non-quadratic local fit leaves periods[i] unchanged.
    """
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    i = int(np.argmax(P))
    if i == 0 or i == P.shape[0] - 1:
        return float(periods[i])

    x0, x1, x2 = freqs[i-1:i+2]
    y0, y1, y2 = P[i-1:i+2]

    if x0 == x1 or x1 == x2 or x0 == x2:
        return float(periods[i])
    slope01 = (y1 - y0) / (x1 - x0)
    slope12 = (y2 - y1) / (x2 - x1)
    a = (slope12 - slope01) / (x2 - x0)
    if not np.isfinite(a) or a >= 0:
        return float(periods[i])
    b = slope01 - a * (x1 + x0)
    vertex = -b / (2.0 * a)
    if not np.isfinite(vertex):
        return float(periods[i])
    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if vertex < lo or vertex > hi:
        return float(periods[i])
    with np.errstate(divide="ignore", invalid="ignore"):
        return float(1.0 / vertex)
```

Wait for increasing/decreasing x, `x0 == x2` duplicate check with strict monotone but finite data. If x0==x2 with no equal adjacent, cannot be monotone unless all equal? Actually increasing x0<x2, decreasing x0>x2; so x0==x2 only all equal? If monotone with duplicates, x0=x2 implies x0=x1=x2. So no issue. But including x0==x2 as degenerate is fine.

Potential issue: If x0==x1 but y0==y1? Unique parabola doesn't exist; return periods[i]. Good.

Potential issue: float(periods[i]) if periods has np.int? fine. P contains ints? cast np.asarray dtype float.

`np.argmax(P)` for empty array would error, but n>=1.

Length mismatch: assume aligned valid.

Now final message before submit? The instruction says submit final code via submit. We can just call submit with code. But maybe include a concise note in final after submit? submit returns PASS/FAIL. We need call submit. Let's do it.
```
<!-- answer -->
import numpy as np

def peak_refine(P, periods, freqs):
    """Return the refined period at the first highest peak.

    Time is O(n) to find the first maximum followed by O(1) refinement, with no input mutation.
    All arithmetic is in double precision; any degenerate or non-downward local fit leaves periods[i] unchanged.
    """
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)

    i = int(np.argmax(P))
    if i == 0 or i == P.shape[0] - 1:
        return float(periods[i])

    x0, x1, x2 = freqs[i - 1:i + 2]
    y0, y1, y2 = P[i - 1:i + 2]

    if x0 == x1 or x1 == x2 or x0 == x2:
        return float(periods[i])

    slope01 = (y1 - y0) / (x1 - x0)
    slope12 = (y2 - y1) / (x2 - x1)
    a = (slope12 - slope01) / (x2 - x0)

    if not np.isfinite(a) or a >= 0:
        return float(periods[i])

    b = slope01 - a * (x1 + x0)
    vertex = -b / (2.0 * a)

    if not np.isfinite(vertex):
        return float(periods[i])

    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if vertex < lo or vertex > hi:
        return float(periods[i])

    with np.errstate(divide="ignore", invalid="ignore"):
        return float(1.0 / vertex)
