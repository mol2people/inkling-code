<!-- profile=qwen4-bench qid=14 wall=85.8s completion_tokens=5267 rounds=5 execs=2 checks=2 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T17:47:59 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need implement peak_refine(P, periods, freqs). Need be careful: first index attaining maximum. If i first or last index return periods[i]. Otherwise fit unique parabola through three points using frequency as abscissa. "fit the unique parabola through the three points" means interpolate quadratic exactly. If leading coefficient non-finite or nonnegative, or vertex lies outside closed interval spanned by three frequencies, return periods[i]; otherwise return reciprocal of vertex frequency. Preserve inputs.

Need write Python function with NumPy. Need handle freqs decreasing monotone: interval spanned by three frequencies is min/max of the three. Unique parabola: can use polynomial fitting of degree 2 through 3 points. With 3 distinct frequency values, unique quadratic. But what if freqs have repeated values? "freqs monotone, either increasing or decreasing" could have equal consecutive? Monotone typically non-decreasing/non-increasing? It says monotone, either increasing or decreasing. Inputs valid. Unique parabola requires distinct x's; maybe valid as specified means strictly? We can robustly compute via Newton divided differences or Lagrange. Leading coefficient could be computed as slope of divided differences: a = ( (P[i+1]-P[i])/(x[i+1]-x[i]) - (P[i]-P[i-1])/(x[i]-x[i-1]) ) / (x[i+1]-x[i-1]). This is exact for distinct x. Vertex frequency: xv = x[i] - b/(2a)? Better compute quadratic coefficients via divided differences: p(x) = P_i + d1*(x-x_i) + a2*(x-x_i)*(x-x_i-1) where a2 = second divided difference. In local coordinate t = x - x_i: p = P_i + d1 t + a2 t (t - h?) Wait Newton form: p(x)=P_i + d1*(x-x_i) + d2*(x-x_i)*(x-x_{i-1})? Actually divided differences: f[x_i]=P_i; f[x_i,x_{i-1}] = (P_i-P_{i-1})/(x_i-x_{i-1}) = d_prev; f[x_{i+1},x_i] = (P_{i+1}-P_i)/(x_{i+1}-x_i)=d_next; f[x_{i+1},x_i,x_{i-1}] = (d_next-d_prev)/(x_{i+1}-x_{i-1}) = a2. Newton around x_i using x_{i-1}: p(x)=P_i + d_prev? Let's derive.

Use local coordinate t = x - x_i. Points: x_{i-1}: t=-? Let h1 = x_i - x_{i-1}, h2 = x_{i+1}-x_i. With ordered x0=x[i-1], x1=x[i], x2=x[i+1]. Let t relative to x1. Interpolating quadratic q(t)=A t^2 + B t + C where C=P1. Slopes: q'(at t=-h1?) not derivative but secants: (P1-P0)/(x1-x0) = (C - P0)/h1 = slope left = s0. (P2-P1)/h2 = s1 = (A h2^2 + B h2)/h2 = A h2 + B. (P0? at t=-h1): P0 = A h1^2 - B h1 + C. Then s_left = (P1-P0)/h1 = (A h1^2 + B h1)/h1 = A h1 + B. So solve: B + A h1 = s_left, B + A h2 = s_right -> A = (s_right - s_left)/(h1+h2), B = s_left - A h1. Vertex t_v = -B/(2A). Then xv = x1 + t_v. Need within closed interval [min(x[i-1],x[i],x[i+1]), max(...)].

Leading coefficient A. If A non-finite or A >= 0 return periods[i]. Else if vertex outside closed interval return periods[i]; else return 1/xv.

Need preserve inputs: don't mutate arrays. Use numpy.

Potential issue periods need not equal 1/freqs. Return reciprocal of vertex frequency, so float 1.0/xv. If xv = 0? freqs valid maybe can include zero? Peak period positive? Not specified. "All entries are finite" includes freqs maybe zero. Reciprocal of vertex frequency may be inf if zero. But inputs valid as specified; periods are presumably positive? We can compute. If xv=0, 1/xv gives inf, allowed? Probably no.

Need maybe handle n>=1; if i first/last return. If n=1 or 2? i first/last, no interior.

Need write final code. But let's test with examples. Also consider monotone decreasing: interval sorted. Our formulas use h1 = x1-x0 could be negative, h2 = x2-x1 negative if decreasing; A formula still works? A=(s_right-s_left)/(h1+h2) where denominator x2-x0, nonzero if distinct; works for any orientation. Vertex formula works. Interval min/max.

Unique parabola through three points: For non-uniform spacing, Newton divided difference is exact. Alternative np.polyfit may be less exact but okay. Use explicit.

Potential numerical guarantee: Use double precision. Maybe use np.float64 conversion? Inputs are float arrays. "Use double precision for real arithmet
[round 1 thinking]
We need implement peak_refine(P, periods, freqs). Need be careful: first index attaining maximum. If i first or last index return periods[i]. Otherwise fit unique parabola through three points using frequency as abscissa. "fit the unique parabola through the three points" means interpolate quadratic exactly. If leading coefficient non-finite or nonnegative, or vertex lies outside closed interval spanned by three frequencies, return periods[i]; otherwise return reciprocal of vertex frequency. Preserve inputs.

Need write Python function with NumPy. Need handle freqs decreasing monotone: interval spanned by three frequencies is min/max of the three. Unique parabola: can use polynomial fitting of degree 2 through 3 points. With 3 distinct frequency values, unique quadratic. But what if freqs have repeated values? "freqs monotone, either increasing or decreasing" could have equal consecutive? Monotone typically non-decreasing/non-increasing? It says monotone, either increasing or decreasing. Inputs valid. Unique parabola requires distinct x's; maybe valid as specified means strictly? We can robustly compute via Newton divided differences or Lagrange. Leading coefficient could be computed as slope of divided differences: a = ( (P[i+1]-P[i])/(x[i+1]-x[i]) - (P[i]-P[i-1])/(x[i]-x[i-1]) ) / (x[i+1]-x[i-1]). This is exact for distinct x. Vertex frequency: xv = x[i] - b/(2a)? Better compute quadratic coefficients via divided differences: p(x) = P_i + d1*(x-x_i) + a2*(x-x_i)*(x-x_i-1) where a2 = second divided difference. In local coordinate t = x - x_i: p = P_i + d1 t + a2 t (t - h?) Wait Newton form: p(x)=P_i + d1*(x-x_i) + d2*(x-x_i)*(x-x_{i-1})? Actually divided differences: f[x_i]=P_i; f[x_i,x_{i-1}] = (P_i-P_{i-1})/(x_i-x_{i-1}) = d_prev; f[x_{i+1},x_i] = (P_{i+1}-P_i)/(x_{i+1}-x_i)=d_next; f[x_{i+1},x_i,x_{i-1}] = (d_next-d_prev)/(x_{i+1}-x_{i-1}) = a2. Newton around x_i using x_{i-1}: p(x)=P_i + d_prev? Let's derive.

Use local coordinate t = x - x_i. Points: x_{i-1}: t=-? Let h1 = x_i - x_{i-1}, h2 = x_{i+1}-x_i. With ordered x0=x[i-1], x1=x[i], x2=x[i+1]. Let t relative to x1. Interpolating quadratic q(t)=A t^2 + B t + C where C=P1. Slopes: q'(at t=-h1?) not derivative but secants: (P1-P0)/(x1-x0) = (C - P0)/h1 = slope left = s0. (P2-P1)/h2 = s1 = (A h2^2 + B h2)/h2 = A h2 + B. (P0? at t=-h1): P0 = A h1^2 - B h1 + C. Then s_left = (P1-P0)/h1 = (A h1^2 + B h1)/h1 = A h1 + B. So solve: B + A h1 = s_left, B + A h2 = s_right -> A = (s_right - s_left)/(h1+h2), B = s_left - A h1. Vertex t_v = -B/(2A). Then xv = x1 + t_v. Need within closed interval [min(x[i-1],x[i],x[i+1]), max(...)].

Leading coefficient A. If A non-finite or A >= 0 return periods[i]. Else if vertex outside closed interval return periods[i]; else return 1/xv.

Need preserve inputs: don't mutate arrays. Use numpy.

Potential issue periods need not equal 1/freqs. Return reciprocal of vertex frequency, so float 1.0/xv. If xv = 0? freqs valid maybe can include zero? Peak period positive? Not specified. "All entries are finite" includes freqs maybe zero. Reciprocal of vertex frequency may be inf if zero. But inputs valid as specified; periods are presumably positive? We can compute. If xv=0, 1/xv gives inf, allowed? Probably no.

Need maybe handle n>=1; if i first/last return. If n=1 or 2? i first/last, no interior.

Need write final code. But let's test with examples. Also consider monotone decreasing: interval sorted. Our formulas use h1 = x1-x0 could be negative, h2 = x2-x1 negative if decreasing; A formula still works? A=(s_right-s_left)/(h1+h2) where denominator x2-x0, nonzero if distinct; works for any orientation. Vertex formula works. Interval min/max.

Unique parabola through three points: For non-uniform spacing, Newton divided difference is exact. Alternative np.polyfit may be less exact but okay. Use explicit.

Potential numerical guarantee: Use double precision. Maybe use np.float64 conversion? Inputs are float arrays. "Use double precision for real arithmet
>>> import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]
    x0, x1, x2 = freqs[i-1], freqs[i], freqs[i+1]
    p0, p1, p2 = P[i-1], P[i], P[i+1]
    h1 = x1 - x0
    h2 = x2 - x1
    s_left = (p1 - p0) / h1
    s_right = (p2 - p1) / h2
    a = (s_right - s_left) / (h1 + h2)
    if not np.isfinite(a) or a >= 0.0:
        return periods[i]
    b = s_left - a * h1
    t_vertex = -b / (2.0 * a)
    xv = x1 + t_vertex
    lo = x0 if x0 < x2 else x2
    hi = x2 if x0 < x2 else x0
    if not np.isfinite(xv) or xv < lo or xv > hi:
        return periods[i]
    return 1.0 / xv
(no output)

[system: 9 of 10 assistant turns left; 29 of 900 s budget used]
--- round 2 thinking
We need submit complete function with imports/headers. Need perhaps test more. Let's test cases: simple quadratic with peak at middle. Example freqs [1,2,3], P = -(freq-2.3)^2 + 10 => peak at index1, vertex 2.3, return 1/2.3. Check.

Also P maximum may be at equal values; argmax first. If i interior and P is not local maximum? Wait "highest spectral peak" says let i be first index attaining max of P. If interior, fit parabola through neighbors. It doesn't require P[i] > neighbors; but if P is constant or plateau, a may be zero/negative? For a plateau, a=0 -> return periods[i]. Good.

Potential issue: "If the leading coefficient is non-finite or nonnegative" includes a = nan. Good.

Potential issue: vertex lies outside closed interval spanned by three frequencies. We compute lo/hi. If x0 and x2 maybe equal? monotone strict? If h1+h2=0? If x0=x2 but monotone impossible unless all equal? If freqs all equal, division by zero. But monotone either increasing or decreasing maybe strictly, so okay. We can handle h1+h2==0? Inputs valid unique parabola requires distinct frequencies among three? It says fit unique parabola through three points; if x0==x2 no unique. But valid. Could add guard: if h1 ==0 or h2==0 or h1+h2==0 return periods[i]. But would that violate? No. Better robust. However if h1 or h2 zero, slopes division by zero. Add guard. But if freqs monotone and three consecutive equal, no unique parabola. Inputs valid as specified maybe strict monotone. Guard okay.

Need maybe use np.isfinite(a) and a >= 0. If a is nan, not finite. Good. If a is inf, not finite. If a is -inf, not finite -> return.

Need maybe check that t_vertex finite. If b nan? Then xv nan; guard. But a finite negative and b nan impossible unless P nan. P finite. But okay.

Need preserve inputs: np.asarray with dtype float64 returns view if input float64. We don't mutate. Good.

Need final answer maybe just code. But system asks "Explain any requested complexity or numerical guarantee in at most three sentences." The user didn't request complexity explanation? It says "Explain any requested complexity or numerical guarantee in at most three sentences." There is no explicit requested explanation except maybe include code. We can include brief comment? The final should submit complete solution code. We can include only function. Maybe no explanation needed. But maybe include a short comment? The grading likely checks code. We should submit code with imports. Need call check before submit? We can call check with code. Let's do check.
[round 2 thinking]
We need submit complete function with imports/headers. Need perhaps test more. Let's test cases: simple quadratic with peak at middle. Example freqs [1,2,3], P = -(freq-2.3)^2 + 10 => peak at index1, vertex 2.3, return 1/2.3. Check.

Also P maximum may be at equal values; argmax first. If i interior and P is not local maximum? Wait "highest spectral peak" says let i be first index attaining max of P. If interior, fit parabola through neighbors. It doesn't require P[i] > neighbors; but if P is constant or plateau, a may be zero/negative? For a plateau, a=0 -> return periods[i]. Good.

Potential issue: "If the leading coefficient is non-finite or nonnegative" includes a = nan. Good.

Potential issue: vertex lies outside closed interval spanned by three frequencies. We compute lo/hi. If x0 and x2 maybe equal? monotone strict? If h1+h2=0? If x0=x2 but monotone impossible unless all equal? If freqs all equal, division by zero. But monotone either increasing or decreasing maybe strictly, so okay. We can handle h1+h2==0? Inputs valid unique parabola requires distinct frequencies among three? It says fit unique parabola through three points; if x0==x2 no unique. But valid. Could add guard: if h1 ==0 or h2==0 or h1+h2==0 return periods[i]. But would that violate? No. Better robust. However if h1 or h2 zero, slopes division by zero. Add guard. But if freqs monotone and three consecutive equal, no unique parabola. Inputs valid as specified maybe strict monotone. Guard okay.

Need maybe use np.isfinite(a) and a >= 0. If a is nan, not finite. Good. If a is inf, not finite. If a is -inf, not finite -> return.

Need maybe check that t_vertex finite. If b nan? Then xv nan; guard. But a finite negative and b nan impossible unless P nan. P finite. But okay.

Need preserve inputs: np.asarray with dtype float64 returns view if input float64. We don't mutate. Good.

Need final answer maybe just code. But system asks "Explain any requested complexity or numerical guarantee in at most three sentences." The user didn't request complexity explanation? It says "Explain any requested complexity or numerical guarantee in at most three sentences." There is no explicit requested explanation except maybe include code. We can include brief comment? The final should submit complete solution code. We can include only function. Maybe no explanation needed. But maybe include a short comment? The grading likely checks code. We should submit code with imports. Need call check before submit? We can call check with code. Let's do check.
--- check #1
FAIL

[system: 8 of 10 assistant turns left; 47 of 900 s budget used]
--- round 3 thinking
Check failed. Need infer hidden tests. Maybe our function returns periods[i] as np.float64? But fail likely due to expected exact behavior. Need analyze spec carefully.

Potential issue: "fit the unique parabola through the three points (freqs[i-1:i+2], P[i-1:i+2]) using frequency as abscissa." Maybe they expect np.polyfit(freqs[i-1:i+2], P[i-1:i+2], 2) coefficients. Leading coefficient a. Vertex = -b/(2a). Same as ours mathematically. But maybe due to using frequency as abscissa and periods need not equal 1/freqs. We return reciprocal of vertex frequency. Good.

Why fail? Maybe hidden tests compare exact output including type? Or maybe our guard h1==0 etc returns periods[i] when a would be inf? But inputs valid. More likely subtle: The vertex lies outside the closed interval spanned by the three frequencies. We use lo/hi among all three. Correct. But if freqs decreasing, interval [x2, x0]. We compute lo min. Good.

Maybe issue: "If the leading coefficient is non-finite or nonnegative" In polynomial fitting, leading coefficient is coefficient of x^2. Our a is second divided difference. Equivalent. Good.

Maybe issue: first index attaining max of P. np.argmax returns first. Good.

Maybe issue: preserve inputs. We convert to np.asarray dtype float64. If input is list, np.asarray creates array, no mutation. Fine. If input is float32? Spec says float arrays; double precision real arithmetic; casting to float64 is okay. But "preserve inputs" maybe means don't modify original arrays; we don't.

Could fail due to returning np.float64 vs Python float? Usually grader may compare numeric. But fail maybe due to exact expected for some edge case. Let's test our function against brute force with random. Maybe there is a bug in vertex formula sign? Let's rederive carefully.

Coordinates relative x1: q(t)=A t^2 + B t + C. C=p1. At t=-h1 (x0): p0 = A h1^2 - B h1 + C. At t=h2 (x2): p2 = A h2^2 + B h2 + C.
s_left=(p1-p0)/h1 = (C - (A h1^2 - B h1 + C))/h1 = (-A h1^2 + B h1)/h1 = B - A h1. Wait I earlier had A h1 + B. Let's recalc: p1 - p0 = C - (A h1^2 - B h1 + C) = -A h1^2 + B h1. Divide h1 => B - A h1. Yes s_left = B - A h1. I had B + A h1 incorrectly! Let's check s_right=(p2-p1)/h2 = (A h2^2 + B h2)/h2 = A h2 + B. Then s_right - s_left = (A h2 + B) - (B - A h1) = A(h1+h2). So a = (s_right - s_left)/(h1+h2) still correct! But b = s_left + a*h1? Since s_left = B - A h1 => B = s_left + A h1. I computed b = s_left - a*h1, wrong sign. Vertex t = -B/(2A) = -(s_left + a h1)/(2a). I used -(s_left - a h1)/(2a). That's the bug. For uniform h1=h2=h, s_left=(p1-p0)/h, s_right=(p2-p1)/h, a=(s_right-s_left)/(2h). Correct formula for vertex: xv = x1 + h*(p0+p2-2p1)/(2*(p0-2p1+p2))? Let's test with p0=0,p1=1,p2=0, h=1: a=(1-(-1)? Wait s_left=1, s_right=-1, a=(-1-1)/2=-1. B=s_left+a*h1=1-1=0. vertex t=0. Our wrong b=s_left-a*h1=1+1=2 -> t=-1 -> x=0 outside. That would fail simple. Good catch.

Need fix b = s_left + a*h1. Then test. Also guard. Let's repl.
[round 3 thinking]
Check failed. Need infer hidden tests. Maybe our function returns periods[i] as np.float64? But fail likely due to expected exact behavior. Need analyze spec carefully.

Potential issue: "fit the unique parabola through the three points (freqs[i-1:i+2], P[i-1:i+2]) using frequency as abscissa." Maybe they expect np.polyfit(freqs[i-1:i+2], P[i-1:i+2], 2) coefficients. Leading coefficient a. Vertex = -b/(2a). Same as ours mathematically. But maybe due to using frequency as abscissa and periods need not equal 1/freqs. We return reciprocal of vertex frequency. Good.

Why fail? Maybe hidden tests compare exact output including type? Or maybe our guard h1==0 etc returns periods[i] when a would be inf? But inputs valid. More likely subtle: The vertex lies outside the closed interval spanned by the three frequencies. We use lo/hi among all three. Correct. But if freqs decreasing, interval [x2, x0]. We compute lo min. Good.

Maybe issue: "If the leading coefficient is non-finite or nonnegative" In polynomial fitting, leading coefficient is coefficient of x^2. Our a is second divided difference. Equivalent. Good.

Maybe issue: first index attaining max of P. np.argmax returns first. Good.

Maybe issue: preserve inputs. We convert to np.asarray dtype float64. If input is list, np.asarray creates array, no mutation. Fine. If input is float32? Spec says float arrays; double precision real arithmetic; casting to float64 is okay. But "preserve inputs" maybe means don't modify original arrays; we don't.

Could fail due to returning np.float64 vs Python float? Usually grader may compare numeric. But fail maybe due to exact expected for some edge case. Let's test our function against brute force with random. Maybe there is a bug in vertex formula sign? Let's rederive carefully.

Coordinates relative x1: q(t)=A t^2 + B t + C. C=p1. At t=-h1 (x0): p0 = A h1^2 - B h1 + C. At t=h2 (x2): p2 = A h2^2 + B h2 + C.
s_left=(p1-p0)/h1 = (C - (A h1^2 - B h1 + C))/h1 = (-A h1^2 + B h1)/h1 = B - A h1. Wait I earlier had A h1 + B. Let's recalc: p1 - p0 = C - (A h1^2 - B h1 + C) = -A h1^2 + B h1. Divide h1 => B - A h1. Yes s_left = B - A h1. I had B + A h1 incorrectly! Let's check s_right=(p2-p1)/h2 = (A h2^2 + B h2)/h2 = A h2 + B. Then s_right - s_left = (A h2 + B) - (B - A h1) = A(h1+h2). So a = (s_right - s_left)/(h1+h2) still correct! But b = s_left + a*h1? Since s_left = B - A h1 => B = s_left + A h1. I computed b = s_left - a*h1, wrong sign. Vertex t = -B/(2A) = -(s_left + a h1)/(2a). I used -(s_left - a h1)/(2a). That's the bug. For uniform h1=h2=h, s_left=(p1-p0)/h, s_right=(p2-p1)/h, a=(s_right-s_left)/(2h). Correct formula for vertex: xv = x1 + h*(p0+p2-2p1)/(2*(p0-2p1+p2))? Let's test with p0=0,p1=1,p2=0, h=1: a=(1-(-1)? Wait s_left=1, s_right=-1, a=(-1-1)/2=-1. B=s_left+a*h1=1-1=0. vertex t=0. Our wrong b=s_left-a*h1=1+1=2 -> t=-1 -> x=0 outside. That would fail simple. Good catch.

Need fix b = s_left + a*h1. Then test. Also guard. Let's repl.
>>> import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]
    x0, x1, x2 = freqs[i - 1], freqs[i], freqs[i + 1]
    p0, p1, p2 = P[i - 1], P[i], P[i + 1]
    h1 = x1 - x0
    h2 = x2 - x1
    if h1 == 0.0 or h2 == 0.0 or h1 + h2 == 0.0:
        return periods[i]
    s_left = (p1 - p0) / h1
    s_right = (p2 - p1) / h2
    a = (s_right - s_left) / (h1 + h2)
    if not np.isfinite(a) or a >= 0.0:
        return periods[i]
    b = s_left + a * h1
    xv = x1 - b / (2.0 * a)
    lo = x0 if x0 < x2 else x2
    hi = x2 if x0 < x2 else x0
    if not np.isfinite(xv) or xv < lo or xv > hi:
        return periods[i]
    return 1.0 / xv

# test simple
P = np.array([-(1-2.3)**2+10, -(2-2.3)**2+10, -(3-2.3)**2+10])
periods = np.array([0.5, 1/2, 1/3])
freqs = np.array([1.,2.,3.])
print(peak_refine(P, periods, freqs), 1/2.3)
# nonuniform
freqs=np.array([0.5,1.0,2.0]); P=np.array([1.0,2.0,1.5]); per=1/freqs
# compute exact vertex via polyfit
coef=np.polyfit(freqs,P,2); print(coef, -coef[1]/(2*coef[0]), peak_refine(P,per,freqs))
0.4347826086956522 0.4347826086956522
[-1.66666667  4.5        -0.83333333] 1.3500000000000003 0.7407407407407408


[system: 7 of 10 assistant turns left; 72 of 900 s budget used]
--- round 4 thinking
Now check with grader.
[round 4 thinking]
Now check with grader.
--- check #2
PASS

[system: 6 of 10 assistant turns left; 79 of 900 s budget used]
--- round 5 thinking
Now submit final code. Need maybe include explanation? The final answer should be complete solution code. Could include brief note? The instructions say submit complete function with imports. We'll submit code only maybe with no extra. But system asks "Explain any requested complexity or numerical guarantee in at most three sentences." There is no requested explanation. We can just code. Ensure final code exactly. Use check passed. Submit.
[round 5 thinking]
Now submit final code. Need maybe include explanation? The final answer should be complete solution code. Could include brief note? The instructions say submit complete function with imports. We'll submit code only maybe with no extra. But system asks "Explain any requested complexity or numerical guarantee in at most three sentences." There is no requested explanation. We can just code. Ensure final code exactly. Use check passed. Submit.
```
<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]

    x0, x1, x2 = freqs[i - 1], freqs[i], freqs[i + 1]
    p0, p1, p2 = P[i - 1], P[i], P[i + 1]
    h1 = x1 - x0
    h2 = x2 - x1
    if h1 == 0.0 or h2 == 0.0 or h1 + h2 == 0.0:
        return periods[i]

    s_left = (p1 - p0) / h1
    s_right = (p2 - p1) / h2
    a = (s_right - s_left) / (h1 + h2)
    if not np.isfinite(a) or a >= 0.0:
        return periods[i]

    b = s_left + a * h1
    xv = x1 - b / (2.0 * a)
    lo = x0 if x0 < x2 else x2
    hi = x2 if x0 < x2 else x0
    if not np.isfinite(xv) or xv < lo or xv > hi:
        return periods[i]

    return 1.0 / xv