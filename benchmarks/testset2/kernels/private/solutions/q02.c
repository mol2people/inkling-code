#include <math.h>

#define TWO_PI 6.2831853071795864769252867665590057683943387987502

double bin_power(const int *t, const double *x, int n, double f)
{
    if (n < 3) return 0.0;

    const double w = TWO_PI * f;
    const int t0 = t[0];
    double a = 0.0, b = 0.0, d = 0.0;
    double gc = 0.0, gs = 0.0, rss = 0.0;

    for (int i = 0; i < n; ++i) {
        const double u = (double)(t[i] - t0);
        const double th = w * u;
        const double c = cos(th);
        const double s = sin(th);
        a += c * c;
        b += c * s;
        d  += s * s;
        gc += c * x[i];
        gs += s * x[i];
        rss += x[i] * x[i];
    }

    const double det = a * d - b * b;
    if (!(rss > 0.0) || !isfinite(det) || !(det > 1e-12 * a * d)) return 0.0;

    double p = (d * gc * gc - 2.0 * b * gc * gs + a * gs * gs)
               / (det * rss);
    if (!isfinite(p)) return 0.0;
    if (p < 0.0) p = 0.0;
    if (p > 1.0) p = 1.0;
    return p;
}
