#include <math.h>

void kalman_downdate(double m, double P, double y, double R,
                     double *m0, double *P0)
{
    if (!isfinite(m) || !isfinite(P) || !isfinite(y) || !isfinite(R)
        || !(R > 0.0) || P < 0.0 || !(P < R)) {
        *m0 = NAN;
        *P0 = NAN;
        return;
    }

    const double d = R - P;          /* exact by Sterbenz when P and R are close */
    *P0 = P * R / d;
    *m0 = m + P * (m - y) / d;
}
