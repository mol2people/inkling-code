#include <math.h>

double spectral_centroid(const double *freq, const double *po, const double *pn,
                         int m, int s, int e, double *spread)
{
    *spread = NAN;
    if (s < 0 || e > m || e - s < 2) return NAN;
    if (!(freq[e - 1] > freq[s]) || !(freq[s] > 0.0)) return NAN;

    double wsum = 0.0, wt = 0.0;
    for (int k = s; k < e; ++k) {
        double w = po[k] - pn[k];
        if (w < 0.0) w = 0.0;
        wsum += w;
        wt += w / freq[k];
    }
    if (!(wsum > 1e-10)) return NAN;

    const double tc = wt / wsum;
    double var = 0.0;
    for (int k = s; k < e; ++k) {
        double w = po[k] - pn[k];
        if (w < 0.0) w = 0.0;
        const double d = 1.0 / freq[k] - tc;
        var += w * d * d;
    }
    *spread = sqrt(fmax(0.0, var / wsum));
    return tc;
}
