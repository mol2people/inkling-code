<!-- profile=inkling-pi qid=7 wall=65.7s completion_tokens=3573 rounds=2 execs=1 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:43:44 -->
<!-- tool transcript (not submitted) -->
```
$ mkdir -p /tmp/kkt && cat > /tmp/kkt/kkt.c <<'EOF'
#include <math.h>

/* Box-constrained KKT gradient correction for minimization.
   A component is zeroed when its negative gradient points out through an
   active face: at the lower face (xi ~ -b) when g_i > 0; at the upper face
   (xi ~ b) when g_i < 0. Distance <= 1e-9 from an active face is treated as active.
   O(n) time, O(1) extra space, inputs are not modified. */
double kkt(const double *x, const double *g, int n, double b)
{
    if (n <= 0) return 0.0;
    double mx = 0.0;
    for (int i = 0; i < n; i++) {
        double gi = g[i];
        if (!isfinite(gi)) return INFINITY;
        double xi = x[i];
        double dist_lower = xi + b;
        double dist_upper = b - xi;
        double out = gi;
        if (dist_lower <= 1e-9) {
            if (gi > 0.0) out = 0.0;
        } else if (dist_upper <= 1e-9) {
            if (gi < 0.0) out = 0.0;
        }
        double a = fabs(out);
        if (a > mx) mx = a;
    }
    return mx;
}
EOF
cat > /tmp/kkt/test.c <<'EOF'
#include <stdio.h>
#include <math.h>
double kkt(const double *, const double *, int, double);
int main(void) {
    double x[4] = {-1.0, 1.0, 0.0, 0.5};
    double g[4] = { 0.3, -0.2, 0.9, -0.1};
    printf("kkt=%.17g (expect 0.9)\n", kkt(x,g,4,1.0));
    double xf[1] = {-1.0}; double gf[1] = {INFINITY};
    printf("kkt=%.17g (expect inf)\n", kkt(xf,gf,1,1.0));
    double xn[1] = {0.0}; double yn[1] = {1.0};
    printf("kkt=%.17g (expect 1.0)\n", kkt(xn,yn,0,1.0));
    printf("kkt=%.17g (expect 1)\n", kkt(xn,yn,1,1.0));
    return 0;
}
EOF
cc -O2 -std=c11 /tmp/kkt/kkt.c /tmp/kkt/test.c -o /tmp/kkt/test && /tmp/kkt/test
kkt=0.90000000000000002 (expect 0.9)
kkt=inf (expect inf)
kkt=0 (expect 1.0)
kkt=1 (expect 1)

```
<!-- answer -->
#include <math.h>

/* Box-constrained KKT gradient correction for minimization on [-b,b]^n.
   Component i is zeroed when its negative gradient points out through an
   active face: at the lower face (xi near -b) when g_i > 0; at the upper
   face (xi near b) when g_i < 0. A face is active when xi is within 1e-9 of
   it. Inputs are not modified. Time O(n), extra space O(1). */
double kkt(const double *x, const double *g, int n, double b)
{
    if (n <= 0) return 0.0;
    double mx = 0.0;
    for (int i = 0; i < n; i++) {
        double gi = g[i];
        if (!isfinite(gi)) return INFINITY;
        double xi = x[i];
        double out = gi;
        if (xi + b <= 1e-9) {
            if (gi > 0.0) out = 0.0;
        } else if (b - xi <= 1e-9) {
            if (gi < 0.0) out = 0.0;
        }
        double a = fabs(out);
        if (a > mx) mx = a;
    }
    return mx;
}
