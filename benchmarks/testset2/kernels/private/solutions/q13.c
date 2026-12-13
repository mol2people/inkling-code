#include <math.h>

static void add_point(double x, double y, long long *m,
                      double *mx, double *my,
                      double *M2x, double *M2y, double *C)
{
    const double nnew = (double)(*m + 1);
    const double dx = x - *mx;
    *mx += dx / nnew;
    const double dy = y - *my;
    *my += dy / nnew;
    *M2x += dx * (x - *mx);
    *M2y += dy * (y - *my);
    *C += dx * (y - *my);
    *m += 1;
}

static void remove_point(double x, double y, long long *m,
                         double *mx, double *my,
                         double *M2x, double *M2y, double *C)
{
    const long long old = *m;
    if (old <= 1) {
        *m = 0;
        *mx = *my = 0.0;
        *M2x = *M2y = *C = 0.0;
        return;
    }
    const double nnew = (double)(old - 1);
    const double dx = x - *mx;
    const double dy = y - *my;
    *mx -= dx / nnew;
    *my -= dy / nnew;
    *M2x -= dx * (x - *mx);
    *M2y -= dy * (y - *my);
    *C -= dx * (y - *my);
    *m = old - 1;
}

int sliding_cov(const double *x, const double *y, int n, int w, double *cov)
{
    if (n < w || w < 2) return 0;

    /* Remove the common offset before accumulating; both shifts are exact
       when the spread is below the offset. */
    const double ox = x[0], oy = y[0];
    long long m = 0;
    double mx = 0.0, my = 0.0, M2x = 0.0, M2y = 0.0, C = 0.0;

    for (int i = 0; i < w; ++i)
        add_point(x[i] - ox, y[i] - oy, &m, &mx, &my, &M2x, &M2y, &C);

    int out = 0;
    cov[out++] = C / (double)(w - 1);

    for (int i = w; i < n; ++i) {
        int s = i - w + 1;
        if (s % w == 0) {
            /* Periodic state rebuild (O(1) amortized): the rolling state
               otherwise carries rounding from every past slide, whose terms
               can exceed the current window's local scale by orders of
               magnitude (e.g. when a series revisits its start value and
               the local product scale collapses). Rebuilding bounds the
               error to O(w) slides of window-local terms. */
            m = 0;
            mx = 0.0; my = 0.0;
            M2x = 0.0; M2y = 0.0; C = 0.0;
            for (int j = s; j < i; ++j)
                add_point(x[j] - ox, y[j] - oy, &m, &mx, &my,
                          &M2x, &M2y, &C);
        } else {
            remove_point(x[i - w] - ox, y[i - w] - oy, &m, &mx, &my,
                         &M2x, &M2y, &C);
        }
        add_point(x[i] - ox, y[i] - oy, &m, &mx, &my, &M2x, &M2y, &C);
        double v = C / (double)(w - 1);
        if (v < 0.0 && v > -1e-300) v = 0.0;
        cov[out++] = v;
    }
    return out;
}
