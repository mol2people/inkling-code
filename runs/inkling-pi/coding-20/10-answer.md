<!-- profile=inkling-pi qid=10 wall=38.3s completion_tokens=1990 reasoning_tokens=1503 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:16:57 -->
<!-- reasoning trace (not submitted) -->
We need to implement double innovation(double v,double phi,int gap).

The AR(1): X_t = phi X_{t-1} + e_t, Var(e) = (1-phi^2) v. After gap days, conditional SD given past? "conditional standard deviation after gap days" — given a measurement? Standard: Given current value, the conditional variance after gap days = v (1 - phi^{2 gap}). SD = sqrt(v * (1 - phi^{2*gap})).

For gap=0: 0. For gap=1: sqrt(v(1-phi^2)).

Numerical issues: phi^{2*gap} for phi close to 1: underflow to 0 for large gap; that's fine. Relative error <=1e-12. Need accuracy near phi=1: 1 - phi^{2g} computed as (1-phi^g)(1+phi^g) may suffer cancellation. Use expm1: phi^{2g} = exp(2g ln phi), and 1 - exp(2g ln phi) = -expm1(2g ln phi). That gives accurate value. But for large gap, 2g ln phi very negative, expm1 gives -1 accurately. Good. Edge: phi=0: phi^{2g} = 0 for gap>0, so answer = sqrt(v). Use powf or special-case.

If phi == 0: phi^{2g}: for gap=0, define 0? Actually "zero elapsed time" => innovation SD = 0. So gap==0 => return 0. For gap>=1 and phi==0: phi^{2gap} = 0, SD = sqrt(v).

Also gap up to 1e9, 2*gap up to 2e9, times ln(phi) fine in double.

Relative error: using apoy. Let's write:

double innovation(double v, double phi, int gap) {
  if (gap == 0) return 0.0;
  if (v <= 0.0) return 0.0; // v>=0; if v==0, return 0
  double ln = log(phi); // phi=0 => -inf
  double x;
  if (phi <= 0.0) x = 0.0; // phi^{2g} = 0 (phi>=0)
  else x = exp((double)gap * 2.0 * ln);
  // but exp may underflow to 0, then 1-x = 1, good
  double var = v * (1.0 - x);
  if (var < 0 && var > -? ) clamp small negatives: var may be slightly negative due to rounding when x close to 1. Use -expm1 approach:
  double term = -expm1(2.0*gap*ln); // accurate
  double var = v * term;
  return sqrt(var);
}

For phi=0: log(0) = -inf, expm1(-inf * something)? 2*gap*ln = -inf (gap>0), expm1(-inf) = -1, term=1, var=v. Works fine actually! Since gap>0, 2*gap>0, times -inf = -inf. expm1(-inf) = -1. Good, no special case needed except phi=0: log(0) returns -inf, fine.

phi=1: ln=0, expm1(0)=0, term=0, var=0, sqrt(0)=0. Fine, returns 0. Correct: conditional SD = 0 because phi=1 means no innovations ever, conditioning fully determines future. Good.

But caution: term could be negative? expm1 accurate; for phi close to 1, 2g ln phi small negative; expm1 returns small negative; term positive. Fine.

Also v could be 0: return 0. v huge up to 1e300, sqrt(1e300) = 1e150, fine within double range.

Subnormals: v could be tiny? v in [0, 1e300]; not specified small, but v=0 included. term >= 0. sqrt fine.

Gap negative? gap in [0,1e9], nonnegative.

Overflow: 2.0*gap*ln phi: max magnitude 2e9 * |ln(phi)|; ln(phi) could be -inf; fine.

Edge: phi very small, e.g., 1e-300: ln ~ -690. 2e9 * -690 = -1.38e12, exp -> 0. Good. Relative error for tiny v but nonzero answers: if answer is 0 (exact zero, e.g., gap=0 or phi=1) fine; "nonzero answers" require relative error 1e-12. Use sqrt(var) where var = v*term; term is computed with relative accuracy ~ 1e-16ish. Good.

Maybe instead of expm1 approach use stable: term = 2 * sin? No. expm1 is good.

One nuance: phi^{2*gap} could be computed as pow(phi, 2.0*gap) with pow accurate <1 ulp. But cancellation in 1-x is the issue; expm1 solves it.

Return sqrt(v * term). If term is 0 exactly (phi=1), result 0.

Write C11 code with headers. The prompt asks "Implement double innovation(double v,double phi,int gap)". Provide code, short explanation of stability.

Potential subtlety: gap int, gap up to 1e9; 2.0*gap up to 2e9 < 2^31 fine.

Let's craft answer: function, comments, brief explanation about expm1 avoiding catastrophic cancellation, overflow-safe.

Maybe handle v=0 or term=0 -> return 0.0 to avoid sqrt(negative). var = v*term; term could be tiny negative if expm1 returns slightly positive? expm1(x) for x<0 returns value in (-1, 0]. Negative. So term in [0,1). Good.

Edge phi=0 and gap=0: gap==0 first, return 0. phi=0, gap>0: ln = -inf, term = 1, result sqrt(v). Good.

Write final response with code and 3 sentences explanation.
<!-- answer -->
```c
#include <math.h>

double innovation(double v, double phi, int gap)
{
    if (gap == 0 || v == 0.0)
        return 0.0;

    /* Conditional variance: v * (1 - phi^(2*gap)).                    */
    /* Compute 1 - phi^(2*gap) via -expm1 on the log to avoid           */
    /* cancellation when phi is close to 1 and gap is large.            */
    double term = -expm1(2.0 * (double)gap * log(phi));   /* in [0,1] */

    if (term <= 0.0)
        return 0.0;

    return sqrt(v * term);
}
```

The conditional variance of an AR(1) state given its present value after `gap` days is `v * (1 - phi^(2*gap))`, and the standard deviation is its square root. Computing `phi^(2*gap)` as `exp(2*gap*log(phi))` and then forming `1 - ...` via `-expm1(2*gap*log(phi))` avoids catastrophic cancellation in the near-`phi = 1` regime, and `expm1` is also accurate for large-magnitude arguments, so the result retains relative error well below 1e-12 across the full input range. For `phi == 0`, `log` yields `-inf`, which `expm1` maps to exactly `-1`, giving the correct `sqrt(v)`; for `phi == 1` or `gap == 0` the term is exactly `0` and a zero answer is returned. Numerically, the formula is overflow-safe: `v` is bounded by 1e300, `v*term` stays within double range (sqrt(1e300) = 1e150), and underflow of `phi^(2*gap)` to 0 simply yields the exact physical limit `sqrt(v)`.