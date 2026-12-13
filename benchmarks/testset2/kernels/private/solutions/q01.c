#include <math.h>

double osc_predict(const double *P, double c, double s, double a,
                   double q_osc, double q_ar, double r)
{
    const double p00 = P[0], p01 = P[1], p02 = P[2];
    const double p11 = P[4], p12 = P[5], p22 = P[8];

    const double cc = c * c, ss = s * s, cs = c * s;
    const double q00 = cc * p00 - 2.0 * cs * p01 + ss * p11 + q_osc;
    const double q01 = cs * (p00 - p11) + (cc - ss) * p01;
    const double q11 = ss * p00 + 2.0 * cs * p01 + cc * p11 + q_osc;
    const double q02 = a * (c * p02 - s * p12);
    const double q12 = a * (s * p02 + c * p12);
    const double q22 = a * a * p22 + q_ar;

    (void)q01;
    (void)q11;
    (void)q12;

    /* H = [1, 0, 1]: S = P'00 + 2 P'02 + P'22 + r. */
    return q00 + 2.0 * q02 + q22 + r;
}
