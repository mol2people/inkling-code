#include <math.h>

double band_excess(const double *freq, const double *po, const double *pn,
                   int m, int s, int e)
{
    if (s < 0 || e > m || e - s < 2) return NAN;
    const double width = freq[e - 1] - freq[s];
    if (!(width > 0.0) || !isfinite(width)) return NAN;

    double d0 = po[s] - pn[s];
    if (d0 < 0.0) d0 = 0.0;
    double area = 0.0;
    for (int k = s; k < e - 1; ++k) {
        double d1 = po[k + 1] - pn[k + 1];
        if (d1 < 0.0) d1 = 0.0;
        area += 0.5 * (d0 + d1) * (freq[k + 1] - freq[k]);
        d0 = d1;
    }
    return area / width;
}
