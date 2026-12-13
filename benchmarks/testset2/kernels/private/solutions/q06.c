#include <math.h>

static void neumaier_add(double *sum, double *comp, double v)
{
    const double t = *sum + v;
    if (fabs(*sum) >= fabs(v))
        *comp += (*sum - t) + v;
    else
        *comp += (v - t) + *sum;
    *sum = t;
}

void lag_cov(const int *t, const double *x, int n, int L,
             double *r, long long *cnt)
{
    for (int k = 0; k <= L; ++k) {
        r[k] = 0.0;
        cnt[k] = 0;
    }
    if (n <= 0) return;

    double ss = 0.0, cs = 0.0;
    for (int i = 0; i < n; ++i) neumaier_add(&ss, &cs, x[i] * x[i]);
    r[0] = (ss + cs) / (double)n;
    cnt[0] = n;

    for (int k = 1; k <= L; ++k) {
        double sum = 0.0, comp = 0.0;
        long long c = 0;
        int j = 0;
        for (int i = 0; i < n; ++i) {
            if (j < i + 1) j = i + 1;
            while (j < n && t[j] - t[i] < k) ++j;
            int jj = j;
            while (jj < n && t[jj] - t[i] == k) {
                neumaier_add(&sum, &comp, x[i] * x[jj]);
                ++c;
                ++jj;
            }
        }
        cnt[k] = c;
        r[k] = (c > 0) ? (sum + comp) / (double)c : 0.0;
    }
}
