<!-- profile=inkling-pi qid=7 wall=72.5s completion_tokens=3674 reasoning_tokens=3385 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:13:56 -->
<!-- reasoning trace (not submitted) -->
We need answer user's prompt. They ask: "C · Constrained REML Each question stands alone. Submit a complete function with imports or headers. Use Python 3 with NumPy, base R, C11 or Go standard library as indicated. Go submissions use package bench. Inputs are valid as specified. Preserve inputs. Use double precision for real arithmetic. Explain any requested complexity or numerical guarantee in at most three sentences.

Implement double kkt(const double *x,const double *g,int n,double b) for minimization on [-b,b]^n. Return the infinity norm of the gradient after zeroing components whose negative gradient points out through an active face. Treat distance <=1e-9 from a face as active. x is feasible, b>=1. Return infinity for any nonfinite gradient and zero for n=0."

Need produce complete function with imports/headers. Since indicated C11? The signature `double kkt(const double *x,const double *g,int n,double b)` is C-style. "C · Constrained REML" likely means C. Need implement function in C11. We need explain complexity/numerical guarantee at most three sentences. Need code. Let's analyze precisely.

We need implement double kkt(const double *x,const double *g,int n,double b) for minimization on [-b,b]^n. Return infinity norm of gradient after zeroing components whose negative gradient points out through an active face. Treat distance <=1e-9 from a face as active. x feasible, b>=1. Return infinity for any nonfinite gradient and zero for n=0.

Interpretation: We have x feasible in [-b,b]^n, gradient g. For minimization, KKT conditions. At bounds, if x_i == lower bound -b and negative gradient g_i points out through active face? Need zero components whose negative gradient points out through active face. Let's derive.

For minimization of f over box, KKT with constraints x_i <= b and -x_i <= b (i.e., x_i >= -b). Gradient g. Active face lower x_i=-b: constraint -? Lower bound x_i >= -b => -x_i <= b? Wait lower bound x_i >= -b equivalent to -x_i <= b? Compare to b: x_i >= -b means -x_i <= b (since multiply by -1: -x_i <= b). Active if x_i == -b. For minimization with constraint x_i >= -b, the feasible directions from lower bound are dx_i >=0. Optimality requires no feasible descent: g_i * dx_i >=0 for all dx_i>=0 => g_i >=0. For minimization, if g_i < 0 at lower bound, decreasing x? Actually decreasing x_i away from lower bound (dx_i<0) is infeasible (since lower bound), increasing x_i has directional derivative g_i dx_i; need g_i >=0 for dx_i>0 to be nonnegative. So at lower bound, if g_i < 0, negative gradient points inward? Let's define negative gradient = -g. Negative gradient direction is direction of steepest descent. At active lower face, feasible descent directions require dx_i>=0. Negative gradient direction -g_i i if g_i<0 gives dx_i = -g_i >0 (feasible) and descent (g_i dx_i = -|g_i|^2 <0). So if at lower bound and g_i<0, negative gradient points inward (into domain), meaning KKT violation (gradient term should be zeroed? hmm). The prompt says "zeroing components whose negative gradient points out through an active face". Negative gradient points out through active face if direction of descent is outside the feasible set. At lower bound x_i=-b, outward is dx_i<0 (below lower bound). Negative gradient direction component is -g_i. If -g_i<0 (i.e. g_i>0) and dx_i<0 is infeasible (out through lower bound). That means negative gradient points out through active face. In that case, for minimization, gradient component should be zeroed? Let's check KKT.

Active lower bound: need g_i >=0 for KKT (no descent). If g_i<0, that's a violation (descent feasible inward). If g_i>0, at lower bound, feasible direction dx_i>=0 has directional derivative g_i dx_i >0, no descent; but gradient points... feasible is dx_i>=0; negative gradient dx_i=-g_i<0 points out through lower boundary. So "negative gradient points out through an active face" means negative gradient component points outward across boundary. At lower face, outward = dx_i <0. negative gradient component -g_i <0 means g_i>0. So zero components with g_i>0 at active lower bound? That would zero positive gradient at lower active. At upper bound x_i=b, outward = dx_i>0. negative gradient component -g_i>0 means g_i<0. So zero components with g_i<0 at active upper bound.

But is that consistent with "after zeroing components whose negative gradient points out through an active face"? Yes: negative gradient (-g) points out through active face. At lower active: -g_i<0 (points downward/out). At upper active: -g_i>0 (points upward/out). Zero those components.

Return infinity norm after zeroing. Equivalent sup_i abs(gat?) with some components set to 0. Need active face distance <=1e-9 from face. x feasible, distance to face = min(x_i - (-b), b - x_i)? Actually active if x_i >= -b? distance <=1e-9 from a face means x_i within tolerance of -b or b. For lower: x_i <= -b + tol? But x_i feasible >= -b. distance to lower face = x_i - (-b) = x_i + b. Active if x_i + b <= 1e-9. For upper: distance = b - x_i; active if b - x_i <= 1e-9. Also exactly on lower if distance zero etc.

Nonfinite gradient return infinity for any nonfinite gradient. Need use isinf/isnan from math.h. Nonfinite x? Inputs valid x feasible, but x could be NaN? "x is feasible" probably finite. Gradient may nonfinite. Return inf. If n=0 return 0.

Need "Constrained REML" maybe irrelevant label. "Each question stands alone. Submit a complete function with imports or headers." So final answer should contain code only? Maybe brief explanation. They requested explain any requested complexity or numerical guarantee in at most three sentences. Need include C11 function. Probably code block with #include <math.h>, <stdint?>; no stdbool maybe. Complete function. Could include comment. Ensure use double precision. Signedness int n maybe nonnegative. Handle NULL? Inputs valid, but n=0 return zero. b>=1. No need.

Need decide exact zeroing rule. Let's double-check phrase: "Return the infinity norm of the gradient after zeroing components whose negative gradient points out through an active face." We zero components whose negative gradient points out through an active face. Need carefully evaluate "points out through an active face" at upper and lower.

At upper face x_i=b active. Negative gradient points out through upper face if (-g_i)>0 (i.e. g_i<0). At lower face x_i=-b active. Outward direction is negative (decreasing x), so negative gradient component (-g_i)<0 (i.e. g_i>0). Yes.

Alternative KKT: For minimization over box, gradient after projection? There is concept projected gradient: for bounds, clip or zero gradient components? Let's compare with known KKT: active lower x_i=-b feasible dx_i>=0; optimal condition g_i >=0 and (−g_i) He? If g_i>0 active lower, feasible descent? none, but gradient points inward? Wait directional derivative g_i dx. If g_i>0 and dx_i>0, f increases. If g_i<0, dx_i>0 decreases f; feasible, violates optimality. So KKT active lower requires g_i >=0. If g_i>0 at lower active, negative gradient component -g_i<0 points out through lower boundary; zeroing it gives 0, norm maybe lower. If g_i<0 at lower active, negative gradient component -g_i>0 points into feasible interior (toward increasing x), not out; keep it. That matches.

At upper face x_i=b feasible dx_i<=0; optimal condition g_i <=0. If g_i<0 and active upper, negative gradient -g_i>0 points out through upper boundary; zero it. If g_i>0 and active upper, negative gradient -g_i<0 points inward (dx_i<0 feasible), keep. Yes.

So zero conditions:
- lower active (x_i + b <= tol) and g_i > 0: new g_i=0. (Strict >? Negative gradient points out through lower active if -g_i <0 -> g_i>0. At g_i=0 no. Strict.)
- upper active (b - x_i <= tol) and g_i < 0: new g_i=0.
But if lower and upper active simultaneously? b>=1 so face width >=1, tolerance 1e-9; width b-(-b)=2b>=2, cannot both be within tol. Good.

Infinity norm of resulting component values; since some set zero. Need max absolute. Since components are not nonnegative (some negatives), we use abs. If all zeroed, return 0. n=0 return 0. Nonfinite gradient: check any g[i] nonfinite -> return isinf(INFINITY) or INFINITY. Use `return INFINITY;` (double). Note INFINITY macro from math.h/c? In C11, INFINITY is in math.h (C99) as float? In C, INFINITY macro expands to HUGE_VAL? Infinity is double. Return double, okay. Could use `__builtin?` no. Use `return INFINITY;`. Or `HUGE_VAL`. Return infinity.

Need mention complexity: O(n) time, O(1) extra. Numerical guarantee: active tolerance exactly 1e-9; nonfinite rejected. Need at most three sentences. Final maybe code block + 2 sentences. Ensure no over-explanation beyond 3 sentences. Need code complete with headers. Use C11 `double kkt(const double *x, const double *g, int n, double b)`. Need include <math.h> only. Maybe include `#include <math.h>`. Good. No need for `stdbool`.

Potential issue: `isinf` and `isnan` are in math.h. Good.

Need preserve inputs. We don't modify x,g. Good.

Use `tol` constant 1e-9. In C, distance <=1e-9 active. lower active if `x[i] <= -b + 1e-9`? Since x_i>=-b, equivalently `x[i] + b <= 1e-9`. Lower condition might be `x[i] <= -b + 1e-9`. Use exact. `x[i] + b <= 1e-9` is less operation, avoids overflow; b>=1. upper: `b - x[i] <= 1e-9`. Good.

Check x feasible but floating rounding maybe x_i slightly less than -b? Valid says feasible, ignore.

Return infinity norm after zeroing. If gradient nonfinite, return infinity regardless of active. Need check before zeroing all. Implementation:
```
static int nonfinite = 0; ...
double max_abs = 0.0;
for (int i=0;i<n;i++) {
  double gi = g[i];
  if (!isfinite(gi)) return INFINITY;
  double gi2 = gi;
  if (x[i] + b <= 1e-9 && gi > 0.0) gi2 = 0.0;
  else if (b - x[i] <= 1e-9 && gi < 0.0) gi2 = 0.0;
  double a = fabs(gi2); if (a > max_abs) max_abs = a;
}
return max_abs;
```
Need handle x not finite? x feasible finite, ignore. Should we check x? Not specified nonfinite for x. Don't return infinity for x. Fine.

n may be int, if n<0? Valid? int n could be negative? Usually n>=0. n=0 return 0. If n<0 return 0? "zero for n=0" only. If negative invalid. Not need. Could if (n <=0) return 0.0. Good.

Potential nuance: b>=1, but n=0 with b any: return 0. Good.

Need include explanation sentence(s). At most three sentences. We can say: "Uses O(n) time and O(1) extra space. Face activity is exactly <=1e-9; nonfinite gradients return infinity." That's two sentences. Need code complete. final answer concise.

Need ensure code compiles in C11. `INFINITY` available. `isfinite` available in C11 math.h. Good. Could use `n <= 0`. `int n` cannot be negative valid. Fine.

Need maybe say "Negative gradient points out" explicitly. Good.

Let's craft final answer with code block and explanation. Ensure exactly not too many sentences? Code comments can include no extra sentences? Fine.

Need satisfy "Submit a complete function with imports or headers." So code. Use double precision. Good.

Potential issue: "after zeroing components whose negative gradient points out through an active face" Could mean start with gradient after zeroing all comps pointing out. Yes.

Let's ensure no need for Python/R/Go because prompt says "Use Python 3 with NumPy, base R, C11 or Go standard library as indicated. Go submissions use package bench." Signature is C function. C11 indicated. Good.

Need maybe include `#include <math.h>` only. It says C · Constrained REML. Fine.

Final with code. Must have 2 or 3 sentences outside code. The code block can contain comment; comments not counted? Okay.
<!-- answer -->
```c
#include <math.h>

double kkt(const double *x, const double *g, int n, double b)
{
    if (n <= 0) return 0.0;

    const double tol = 1e-9;
    double max_abs = 0.0;

    for (int i = 0; i < n; ++i) {
        double gi = g[i];
        if (!isfinite(gi)) return INFINITY;

        if (x[i] + b <= tol && gi > 0.0) {
            gi = 0.0;              /* negative gradient points out through lower face */
        } else if (b - x[i] <= tol && gi < 0.0) {
            gi = 0.0;              /* negative gradient points out through upper face */
        }

        double a = fabs(gi);
        if (a > max_abs) max_abs = a;
    }

    return max_abs;
}
```

O(n) time and O(1) extra space; activation uses distance <= 1e-9 and any nonfinite gradient returns infinity.