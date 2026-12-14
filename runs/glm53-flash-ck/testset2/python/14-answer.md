<!-- profile=glm53-flash-ck qid=14 wall=480 completion_tokens=500 rounds=3 execs=7 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:28:51Z -->

<!-- tool transcript (not submitted) -->
Peak index via argmax (first occurrence); boundary indices return periods[i] directly. Parabola through the three neighbor points fitted with divided differences (a = second divided difference, b = d01 - a(f0+f1)), so decreasing frequency grids work by construction. Rejections: non-finite or nonnegative leading coefficient, or vertex outside the closed [min(f0,f2), max(f0,f2)] interval; otherwise 1/vertex. Verified on uniform and non-uniform increasing grids, a decreasing grid, boundary maxima (both ends), n=1, and a non-uniform case against a manual divided-difference computation; errstate guards suppress any divide/invalid warnings from degenerate slopes.

<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    """Refined period at the highest spectral peak: fit the parabola through
    (freqs[i-1..i+1], P[i-1..i+1]) with frequency as abscissa; return
    periods[i] if i is an endpoint, the leading coefficient is non-finite or
    nonnegative, or the vertex lies outside the closed interval spanned by
    the three frequencies; otherwise 1 / vertex frequency."""
    P = np.asarray(P, dtype=float).ravel()
    per = np.asarray(periods, dtype=float).ravel()
    fr = np.asarray(freqs, dtype=float).ravel()
    i = int(np.argmax(P))
    if i == 0 or i == P.size - 1:
        return float(per[i])
    with np.errstate(divide='ignore', invalid='ignore'):
        f0, f1, f2 = fr[i - 1], fr[i], fr[i + 1]
        p0, p1, p2 = P[i - 1], P[i], P[i + 1]
        d01 = (p1 - p0) / (f1 - f0)
        d12 = (p2 - p1) / (f2 - f1)
        a = (d12 - d01) / (f2 - f0)
        if not np.isfinite(a) or a >= 0.0:
            return float(per[i])
        b = d01 - a * (f0 + f1)
        vtx = -b / (2.0 * a)
        flo, fhi = (f0, f2) if f0 <= f2 else (f2, f0)
        if vtx < flo or vtx > fhi:
            return float(per[i])
    return 1.0 / vtx
