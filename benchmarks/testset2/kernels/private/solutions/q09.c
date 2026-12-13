#include <math.h>

/*
    Smallest eigenvalue of a finite symmetric 3x3 matrix, computed with a
    closed-form (trigonometric) eigensolver carried out in double-double
    (dd) arithmetic, ~106-bit significand.

    The classical Smith normalization (divide A - q*I by p = rms deviation)
    loses cluster splittings: the splitting g enters the determinant only at
    second order, 1 - r = O(g^2/p^2), so a double-precision determinant
    cannot separate pairs closer than g ~ p*sqrt(u).  Carrying q, p, the
    normalized matrix, its determinant, and the root formation in dd keeps
    1 - r meaningful down to ~1e-32 and resolves splittings to that level.

    p is computed from the same centered entries that are divided by it, and
    every division by a small integer uses dd_div on the exact integer, so
    no rounded-constant bias (which would shift det(C)/2 absolutely and
    merge clusters) enters the chain; no fixed rounding-threshold
    degeneracy test is used and no eigenvalue cluster is merged.
*/

static void two_sum(double a, double b, double *s, double *e)
{
    *s = a + b;
    double bb = *s - a;
    double aa = *s - bb;
    *e = (a - aa) + (b - bb);
}

static void two_prod(double a, double b, double *s, double *e)
{
    *s = a * b;
    *e = fma(a, b, -*s);
}

/* (ah,al) + (bh,bl) */
static void dd_add(double ah, double al, double bh, double bl,
                   double *sh, double *sl)
{
    double s, e;
    two_sum(ah, bh, &s, &e);
    two_sum(al, bl, &al, &bl);          /* reuse: al+bl */
    two_sum(s, e + al + bl, sh, sl);
}

/* (ah,al) - (bh,bl) */
static void dd_sub(double ah, double al, double bh, double bl,
                   double *sh, double *sl)
{
    dd_add(ah, al, -bh, -bl, sh, sl);
}

/* (ah,al) * (bh,bl); relative error ~1e-32 for O(1) operands */
static void dd_mul(double ah, double al, double bh, double bl,
                   double *sh, double *sl)
{
    double p, e;
    two_prod(ah, bh, &p, &e);
    double cross = fma(ah, bl, al * bh);
    two_sum(p, e + cross, sh, sl);
}

/* (ah,al) / (bh,bl) */
static void dd_div(double ah, double al, double bh, double bl,
                   double *qh, double *ql)
{
    double q1 = ah / bh;
    double ph, pl;
    two_prod(q1, bh, &ph, &pl);
    /* residual = (ah - q1*bh) + al - q1*bl */
    double rh, rl;
    dd_sub(ah, al, ph, pl, &rh, &rl);
    double ch, cl;
    two_prod(q1, bl, &ch, &cl);
    dd_sub(rh, rl, ch, cl, &rh, &rl);
    double q2 = (rh + rl) / bh;
    two_sum(q1, q2, qh, ql);
}

/* sqrt of a nonnegative dd */
static void dd_sqrt(double ah, double al, double *sh, double *sl)
{
    double s = sqrt(ah);
    double sh2, sl2;
    two_prod(s, s, &sh2, &sl2);
    double rh, rl;
    dd_sub(ah, al, sh2, sl2, &rh, &rl);
    double e = (rh + rl) / (2.0 * s);
    two_sum(s, e, sh, sl);
}

double mineig3(const double *A)
{
    double maxabs = 0.0;
    for (int i = 0; i < 9; ++i) {
        double v = fabs(A[i]);
        if (v > maxabs) maxabs = v;
    }
    if (maxabs == 0.0) return 0.0;

    /* power-of-two scale: b_ij = A_ij / 2^k is exact, max|b| in [0.5, 1) */
    int expon;
    (void)frexp(maxabs, &expon);
    double scale = ldexp(1.0, expon);
    double b00 = A[0] / scale, b01 = A[1] / scale, b02 = A[2] / scale;
    double b11 = A[4] / scale, b12 = A[5] / scale, b22 = A[8] / scale;

    /* q = trace/3 in dd; divide by the exact integer 3 rather than
       multiplying by the rounded double 1/3, whose ~0.5 ulp relative bias
       would otherwise shift every centered entry (and hence det(C)/2,
       absolutely) and destroy splittings with 1 - r ~ 1e-20. */
    double s1h, s1l, s2h, s2l, qh, ql;
    two_sum(b00, b11, &s1h, &s1l);
    dd_add(s1h, s1l, b22, 0.0, &s2h, &s2l);
    dd_div(s2h, s2l, 3.0, 0.0, &qh, &ql);

    /* centered entries in dd */
    double m00h, m00l, m11h, m11l, m22h, m22l;
    dd_sub(b00, 0.0, qh, ql, &m00h, &m00l);
    dd_sub(b11, 0.0, qh, ql, &m11h, &m11l);
    dd_sub(b22, 0.0, qh, ql, &m22h, &m22l);

    /* T2 = trace(M^2) = m00^2 + m11^2 + m22^2 + 2*(b01^2+b02^2+b12^2) */
    double t2h = 0.0, t2l = 0.0, ph, pl;
    dd_mul(m00h, m00l, m00h, m00l, &ph, &pl);  dd_add(t2h, t2l, ph, pl, &t2h, &t2l);
    dd_mul(m11h, m11l, m11h, m11l, &ph, &pl);  dd_add(t2h, t2l, ph, pl, &t2h, &t2l);
    dd_mul(m22h, m22l, m22h, m22l, &ph, &pl);  dd_add(t2h, t2l, ph, pl, &t2h, &t2l);
    two_prod(b01, b01, &ph, &pl);    dd_add(t2h, t2l, 2.0 * ph, 2.0 * pl, &t2h, &t2l);
    two_prod(b02, b02, &ph, &pl);    dd_add(t2h, t2l, 2.0 * ph, 2.0 * pl, &t2h, &t2l);
    two_prod(b12, b12, &ph, &pl);    dd_add(t2h, t2l, 2.0 * ph, 2.0 * pl, &t2h, &t2l);
    if (t2h == 0.0 && t2l == 0.0) return scale * qh;   /* A = q*I */

    /* p = rms deviation, in dd; divide by the exact integer 6 (see the
       comment on q above: a relative bias e in p shifts r by -3*e
       absolutely, so p must be accurate to ~1e-32, not to 1 ulp). */
    dd_div(t2h, t2l, 6.0, 0.0, &ph, &pl);
    dd_sqrt(ph, pl, &ph, &pl);

    /* normalized matrix entries in dd: c_ij = (A_ij - q*I_ij)/p */
    double c00h, c00l, c11h, c11l, c22h, c22l;
    double c01h, c01l, c02h, c02l, c12h, c12l;
    dd_div(m00h, m00l, ph, pl, &c00h, &c00l);
    dd_div(m11h, m11l, ph, pl, &c11h, &c11l);
    dd_div(m22h, m22l, ph, pl, &c22h, &c22l);
    dd_div(b01, 0.0, ph, pl, &c01h, &c01l);
    dd_div(b02, 0.0, ph, pl, &c02h, &c02l);
    dd_div(b12, 0.0, ph, pl, &c12h, &c12l);

    /* r = det(C)/2 in dd; mathematically |r| <= 1, with equality only for
       an exactly degenerate pair (at the minimum for r = +1). */
    double a1h, a1l, a2h, a2l;
    double d1h, d1l, d2h, d2l, d3h, d3l;
    double e1h, e1l, e2h, e2l, e3h, e3l;
    dd_mul(c11h, c11l, c22h, c22l, &a1h, &a1l);
    dd_mul(c12h, c12l, c12h, c12l, &a2h, &a2l);
    dd_sub(a1h, a1l, a2h, a2l, &d1h, &d1l);
    dd_mul(c00h, c00l, d1h, d1l, &e1h, &e1l);

    dd_mul(c01h, c01l, c22h, c22l, &a1h, &a1l);
    dd_mul(c12h, c12l, c02h, c02l, &a2h, &a2l);
    dd_sub(a1h, a1l, a2h, a2l, &d2h, &d2l);
    dd_mul(c01h, c01l, d2h, d2l, &e2h, &e2l);

    dd_mul(c01h, c01l, c12h, c12l, &a1h, &a1l);
    dd_mul(c11h, c11l, c02h, c02l, &a2h, &a2l);
    dd_sub(a1h, a1l, a2h, a2l, &d3h, &d3l);
    dd_mul(c02h, c02l, d3h, d3l, &e3h, &e3l);

    double rh, rl;
    dd_add(e1h, e1l, e3h, e3l, &rh, &rl);
    dd_sub(rh, rl, e2h, e2l, &rh, &rl);
    /* halve (exact) */
    rh *= 0.5; rl *= 0.5;
    if (rh > 1.0 || (rh == 1.0 && rl > 0.0)) { rh = 1.0; rl = 0.0; }
    else if (rh < -1.0 || (rh == -1.0 && rl < 0.0)) { rh = -1.0; rl = 0.0; }

    /* t = 1 - r in dd; 3*phi = acos(r) = 2*asin(sqrt(t/2)), stable for
       t -> 0 (nearly degenerate pair at the minimum) and t -> 2. */
    double th, tl;
    dd_sub(1.0, 0.0, rh, rl, &th, &tl);
    if (th < 0.0 || (th == 0.0 && tl < 0.0)) { th = 0.0; tl = 0.0; }
    else if (th > 2.0) { th = 2.0; tl = 0.0; }

    double a3;
    if (th == 0.0 && tl == 0.0) {
        a3 = 0.0;                       /* exactly degenerate pair at the minimum */
    } else {
        double xh, xl;
        dd_mul(th, tl, 0.5, 0.0, &xh, &xl);
        dd_sqrt(xh, xl, &xh, &xl);
        a3 = asin(xh);
        if (xl != 0.0 && xh < 1.0) {
            double denom = sqrt((1.0 - xh) * (1.0 + xh));
            if (denom > 0.0) a3 += xl / denom;
        }
        a3 *= 2.0;
    }
    double phi = a3 / 3.0;

    /* roots lambda_k = q + p * 2*cos(phi + 2*pi*k/3), formed in dd */
    const double twopi3 = 2.094395102393195492308428922186335256130;
    double eminh = 0.0, eminl = 0.0;
    for (int k = 0; k < 3; ++k) {
        double ck = cos(phi + (double)k * twopi3);
        double mh, ml, lh, ll;
        dd_mul(2.0 * ck, 0.0, ph, pl, &mh, &ml);
        dd_add(qh, ql, mh, ml, &lh, &ll);
        if (k == 0 || lh < eminh || (lh == eminh && ll < eminl)) {
            eminh = lh; eminl = ll;
        }
    }
    return scale * eminh;
}
