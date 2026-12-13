#include <math.h>

void rayleigh(const double *ang, int n, double out[4])
{
    double C = 0.0, S = 0.0;
    long long m = 0;

    for (int i = 0; i < n; ++i) {
        if (!isfinite(ang[i])) continue;
        C += cos(ang[i]);
        S += sin(ang[i]);
        ++m;
    }

    if (m == 0) {
        out[0] = NAN; out[1] = NAN; out[2] = NAN; out[3] = NAN;
        return;
    }

    const double md = (double)m;
    const double R = hypot(C, S);
    const double R2 = R * R;
    const double Rbar = R / md;
    const double Z = R2 / md;
    const double mean = (R > 0.0) ? atan2(S, C) : NAN;

    double p;
    if (m == 1) {
        p = 1.0;
    } else {
        const double m2 = md * md;
        const double r2 = (R2 < m2) ? R2 : m2;
        double rad = 1.0 + 4.0 * md + 4.0 * (m2 - r2);
        if (rad < 0.0) rad = 0.0;
        const double den = sqrt(rad) + 1.0 + 2.0 * md;
        p = exp(-4.0 * r2 / den);
        if (p < 0.0) p = 0.0;
        if (p > 1.0) p = 1.0;
    }

    out[0] = Rbar;
    out[1] = Z;
    out[2] = p;
    out[3] = mean;
}
