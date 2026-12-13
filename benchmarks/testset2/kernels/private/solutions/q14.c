#include <math.h>

typedef struct {
    long long m;
    double mean;
    double M2;
} var1;

static void var_add(var1 *v, double z)
{
    const double nnew = (double)(v->m + 1);
    const double d = z - v->mean;
    v->mean += d / nnew;
    v->M2 += d * (z - v->mean);
    v->m += 1;
}

static double var_value(const var1 *v)
{
    return (v->m >= 3) ? v->M2 / (double)(v->m - 1) : NAN;
}

double supplier_weight(const int *t, const double *s, const double *e, int n)
{
    long long both = 0;
    double mde = 0.0, mdf = 0.0, M2f = 0.0, C = 0.0;

    int prev = -1;
    for (int i = 0; i < n; ++i) {
        if (!isfinite(s[i]) || !isfinite(e[i])) continue;
        if (prev >= 0) {
            const long long dt = (long long)t[i] - (long long)t[prev];
            if (dt >= 1 && dt <= 3) {
                const double sc = sqrt((double)dt);
                const double ds = (s[i] - s[prev]) / sc;
                const double de = (e[i] - e[prev]) / sc;
                const double diff = de - ds;
                const double nnew = (double)(both + 1);
                const double dde = de - mde;
                mde += dde / nnew;
                const double ddf = diff - mdf;
                mdf += ddf / nnew;
                M2f += ddf * (diff - mdf);
                C += dde * (diff - mdf);
                ++both;
            }
        }
        prev = i;
    }

    if (both >= 5) {
        const double vd = M2f / (double)(both - 1);
        if (isfinite(vd) && vd > 1e-10) {
            const double cov = C / (double)(both - 1);
            double w = cov / vd;
            if (w < 0.0) w = 0.0;
            if (w > 1.0) w = 1.0;
            return w;
        }
    }

    var1 vs = {0, 0.0, 0.0}, ve = {0, 0.0, 0.0};
    for (int lane = 0; lane < 2; ++lane) {
        const double *z = (lane == 0) ? s : e;
        var1 *acc = (lane == 0) ? &vs : &ve;
        prev = -1;
        for (int i = 0; i < n; ++i) {
            if (!isfinite(z[i])) continue;
            if (prev >= 0) {
                const long long dt = (long long)t[i] - (long long)t[prev];
                if (dt >= 1 && dt <= 3)
                    var_add(acc, (z[i] - z[prev]) / sqrt((double)dt));
            }
            prev = i;
        }
    }
    const double v_s = var_value(&vs);
    const double v_e = var_value(&ve);
    if (isfinite(v_s) && isfinite(v_e) && v_s + v_e > 1e-10) {
        double w = v_e / (v_s + v_e);
        if (w < 0.0) w = 0.0;
        if (w > 1.0) w = 1.0;
        return w;
    }
    return 0.5;
}
