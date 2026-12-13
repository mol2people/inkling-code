#include <math.h>

void rts1(const double *mf, const double *Pf, const int *gap, int n,
          double phi, double q, double *ms)
{
    if (n <= 0) return;
    ms[n - 1] = mf[n - 1];
    if (n == 1) return;

    const double lp = (phi > 0.0) ? log(phi) : -INFINITY;
    for (int k = n - 2; k >= 0; --k) {
        const int d = gap[k + 1];
        double a, b;
        if (phi > 0.0) {
            const double ex = lp * (double)d;
            a = exp(ex);
            b = -expm1(2.0 * ex);
        } else {
            a = (d == 0) ? 1.0 : 0.0;
            b = (d == 0) ? 0.0 : 1.0;
        }
        const double aa = a * a;
        const double Ppred = aa * Pf[k] + q * b;
        const double J = (Ppred > 0.0) ? a * Pf[k] / Ppred : 0.0;
        ms[k] = mf[k] + J * (ms[k + 1] - a * mf[k]);
    }
}
