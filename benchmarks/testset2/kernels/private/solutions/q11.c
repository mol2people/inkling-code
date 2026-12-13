#include <math.h>

#define TWO_PI 6.2831853071795864769252867665590057683943387987502

void amp_phase(const double *t, const double *c, const double *s, int n,
               double T, double out[4])
{
    if (n <= 0) {
        out[0] = NAN; out[1] = NAN; out[2] = NAN; out[3] = NAN;
        return;
    }

    double amax = 0.0;
    for (int i = 0; i < n; ++i) {
        const double a = hypot(c[i], s[i]);
        if (a > amax) amax = a;
    }

    double mean = 0.0, M2 = 0.0;
    for (int i = 0; i < n; ++i) {
        const double a = (amax > 0.0) ? hypot(c[i], s[i]) / amax : 0.0;
        const double d = a - mean;
        mean += d / (double)(i + 1);
        M2 += d * (a - mean);
    }
    const double mean_a = mean * amax;
    out[0] = mean_a;
    if (mean_a > 1e-12) {
        /* population variance */
        const double var = (n > 1) ? M2 / (double)n : 0.0;
        out[1] = sqrt(fmax(0.0, var)) / mean;
    } else {
        out[1] = 0.0;
    }

    double sum_a = 0.0, sc = 0.0, ss = 0.0;
    const double om = TWO_PI / T;
    for (int i = 0; i < n; ++i) {
        sum_a += hypot(c[i], s[i]);
        const double th = om * fmod(t[i], T);
        const double ct = cos(th);
        const double st = sin(th);
        sc += c[i] * ct + s[i] * st;
        ss += s[i] * ct - c[i] * st;
    }
    if (sum_a > 0.0) {
        const double phasor = hypot(sc, ss);
        out[2] = atan2(ss, sc);
        double conc = phasor / sum_a;
        if (conc > 1.0) conc = 1.0;
        if (conc < 0.0) conc = 0.0;
        out[3] = conc;
    } else {
        out[2] = NAN;
        out[3] = NAN;
    }
}
