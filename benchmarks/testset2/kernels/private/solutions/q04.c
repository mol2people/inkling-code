#include <math.h>

int pair_moments(const double *x, const double *y, int n, double out[5])
{
    double ox = 0.0, oy = 0.0;
    int have_offset = 0;
    for (int i = 0; i < n; ++i) {
        if (isfinite(x[i]) && isfinite(y[i])) {
            ox = x[i];
            oy = y[i];
            have_offset = 1;
            break;
        }
    }
    (void)have_offset;

    long long m = 0;
    double mx = 0.0, my = 0.0;
    double M2x = 0.0, M2y = 0.0, Cxy = 0.0;

    for (int i = 0; i < n; ++i) {
        if (!isfinite(x[i]) || !isfinite(y[i])) continue;
        const double xs = x[i] - ox;
        const double ys = y[i] - oy;
        ++m;
        const double dx = xs - mx;
        mx += dx / (double)m;
        const double dy = ys - my;
        my += dy / (double)m;
        M2x += dx * (xs - mx);
        M2y += dy * (ys - my);
        Cxy += dx * (ys - my);
    }

    if (m == 0) {
        for (int k = 0; k < 5; ++k) out[k] = NAN;
        return 0;
    }

    out[0] = mx + ox;
    out[1] = my + oy;
    if (m < 2) {
        out[2] = NAN;
        out[3] = NAN;
        out[4] = NAN;
    } else {
        const double den = (double)(m - 1);
        out[2] = M2x / den;
        out[3] = M2y / den;
        out[4] = Cxy / den;
    }
    return (int)m;
}
