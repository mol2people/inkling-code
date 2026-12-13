#include <math.h>
#include <stdlib.h>

static int cmp_double(const void *pa, const void *pb)
{
    const double a = *(const double *)pa;
    const double b = *(const double *)pb;
    return (a > b) - (a < b);
}

double quantile(const double *x, int n, double p, double *work)
{
    int m = 0;
    for (int i = 0; i < n; ++i) {
        if (isfinite(x[i])) work[m++] = x[i];
    }
    if (m == 0) return NAN;

    qsort(work, (size_t)m, sizeof(double), cmp_double);

    if (!(p > 0.0)) p = 0.0;
    if (p > 1.0) p = 1.0;
    const double q = (double)(m - 1) * p;
    const double fl = floor(q);
    const int lo = (int)fl;
    if (lo >= m - 1) return work[m - 1];

    const double frac = q - fl;
    return work[lo] + frac * (work[lo + 1] - work[lo]);
}
