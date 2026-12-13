#include <math.h>

#define TWO_PI 6.2831853071795864769252867665590057683943387987502

double bt_power(const int *t, const double *x, int n, int L, double f)
{
    if (n <= 1 || L < 1) return 0.0;

    double scale = 0.0;
    for (int i = 0; i < n; ++i) {
        const double v = fabs(x[i]);
        if (v > scale) scale = v;
    }
    if (!(scale > 0.0) || !isfinite(scale)) return 0.0;

    double r0 = 0.0;
    for (int i = 0; i < n; ++i) {
        const double v = x[i] / scale;
        r0 += v * v;
    }
    r0 /= (double)n;
    if (!(r0 > 0.0)) return 0.0;

    double bt = r0;
    for (int k = 1; k <= L; ++k) {
        double sum = 0.0;
        long long c = 0;
        int j = 0;
        for (int i = 0; i < n; ++i) {
            if (j < i + 1) j = i + 1;
            while (j < n && t[j] - t[i] < k) ++j;
            int jj = j;
            while (jj < n && t[jj] - t[i] == k) {
                sum += (x[i] / scale) * (x[jj] / scale);
                ++c;
                ++jj;
            }
        }
        if (c > 0) {
            const double rk = sum / (double)c;
            double w = 1.0 - (double)k / (double)L;
            if (w < 0.0) w = 0.0;
            bt += 2.0 * w * rk * cos(TWO_PI * f * (double)k);
        }
    }

    double p = bt / r0;
    if (!isfinite(p)) return 0.0;
    return (p > 0.0) ? p : 0.0;
}
