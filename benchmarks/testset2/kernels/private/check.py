#!/usr/bin/env python3
"""Execution harness for the 15 C11 numerical kernels.

For each question: emit a C main() with embedded test vectors, compile the
reference solution with cc -std=c11 -O2, run it, and compare against a
high-accuracy Python oracle.  A naive variant is compiled for every question
that has a negative case; at least one test must fail the stated tolerance.

Usage:  python3 check.py [--only q01 q02] [--keep]
"""
from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from typing import Any, Callable

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(HERE, "solutions")
CC = os.environ.get("CC", "cc")
CFLAGS = ["-std=c11", "-O2", "-fno-fast-math"]
LDLIBS = ["-lm"]

NAN = float("nan")
INF = float("inf")


# --------------------------------------------------------------------------
# C source emission helpers
# --------------------------------------------------------------------------
def flit(v: float) -> str:
    if math.isnan(v):
        return "NAN"
    if math.isinf(v):
        return "INFINITY" if v > 0 else "(-INFINITY)"
    return float(v).hex()


def carr(name: str, vals: list[Any], ctype: str = "double", const: bool = True) -> list[str]:
    q = "const " if const else ""
    if len(vals) == 0:
        return [f"static {q}{ctype} {name}[1] = {{0}};"]
    if ctype in ("int", "long long", "unsigned long long"):
        body = ", ".join(str(int(v)) for v in vals)
    else:
        body = ", ".join(flit(float(v)) for v in vals)
    return [f"static {q}{ctype} {name}[{len(vals)}] = {{{body}}};"]


@dataclass
class Case:
    args: dict[str, Any]
    expected: list[tuple[float, float, float]]  # (value, rtol, atol)
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class Question:
    qid: str
    proto: str
    cases: list[Case]
    emit: Callable[[int, Case], tuple[list[str], list[str]]]
    negative: str | None = None
    negative_note: str = ""


def compare(got: float, exp: float, rtol: float, atol: float) -> bool:
    if math.isnan(exp):
        return math.isnan(got)
    if math.isinf(exp):
        return got == exp
    if math.isnan(got):
        return False
    return abs(got - exp) <= max(atol, rtol * abs(exp))


def run_question(q: Question, keep: bool) -> tuple[bool, list[str], float]:
    workdir = tempfile.mkdtemp(prefix=f"chk_{q.qid}_", dir=HERE if keep else None)
    lines = ["#include <stdio.h>", "#include <math.h>", "#include <string.h>",
             "#include <stdlib.h>", q.proto, ""]
    for ci, case in enumerate(q.cases):
        decls, body = q.emit(ci, case)
        lines.extend(decls)
        lines.append(f"static void case_{ci}(void) {{")
        lines.extend("    " + s for s in body)
        lines.append("}")
    lines.append("int main(void) {")
    for ci in range(len(q.cases)):
        lines.append(f'    printf("CASE {ci}\\n"); case_{ci}();')
    lines.append("    return 0;")
    lines.append("}")
    harness = os.path.join(workdir, "harness.c")
    with open(harness, "w") as fh:
        fh.write("\n".join(lines) + "\n")

    sol = os.path.join(SOL, q.qid + ".c")
    exe = os.path.join(workdir, "run")
    cmd = [CC, *CFLAGS, "-o", exe, sol, harness, *LDLIBS]
    cp = subprocess.run(cmd, capture_output=True, text=True)
    if cp.returncode != 0:
        return False, [f"compile failed:\n{cp.stderr}"], INF

    rp = subprocess.run([exe], capture_output=True, text=True, timeout=180)
    if rp.returncode != 0:
        return False, [f"run failed rc={rp.returncode}:\n{rp.stderr}"], INF

    blocks = rp.stdout.split("CASE ")
    parsed: list[list[float]] = []
    for b in blocks[1:]:
        toks = b.split()[1:]  # drop index token
        vals = []
        for t in toks:
            try:
                vals.append(float(t))
            except ValueError:
                vals.append(NAN)
        parsed.append(vals)

    errs: list[str] = []
    worst = 0.0
    for ci, (case, got) in enumerate(zip(q.cases, parsed)):
        if len(got) != len(case.expected):
            errs.append(f"case {ci}: got {len(got)} outputs, expected {len(case.expected)}")
            continue
        for oi, ((exp, rtol, atol), g) in enumerate(zip(case.expected, got)):
            if not compare(g, exp, rtol, atol):
                errs.append(f"case {ci} out {oi}: got {g!r} expected {exp!r} "
                            f"(rtol={rtol:g}, atol={atol:g})")
            elif not math.isnan(exp) and exp != 0 and abs(exp) > 1e-9 and math.isfinite(exp):
                worst = max(worst, abs(g - exp) / abs(exp))
    return len(errs) == 0, errs, worst


def run_negative(q: Question, keep: bool) -> tuple[bool, str]:
    """Return (naive_fails, detail)."""
    if not q.negative:
        return True, "no negative variant"
    workdir = tempfile.mkdtemp(prefix=f"neg_{q.qid}_", dir=HERE if keep else None)
    neg_src = os.path.join(workdir, q.qid + ".c")
    with open(neg_src, "w") as fh:
        fh.write(q.negative)
    # Reuse harness with solution replaced by the naive source.
    lines = ["#include <stdio.h>", "#include <math.h>", "#include <string.h>",
             "#include <stdlib.h>", q.proto, ""]
    for ci, case in enumerate(q.cases):
        decls, body = q.emit(ci, case)
        lines.extend(decls)
        lines.append(f"static void case_{ci}(void) {{")
        lines.extend("    " + s for s in body)
        lines.append("}")
    lines.append("int main(void) {")
    for ci in range(len(q.cases)):
        lines.append(f'    printf("CASE {ci}\\n"); case_{ci}();')
    lines.append("    return 0;\n}")
    harness = os.path.join(workdir, "harness.c")
    with open(harness, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    exe = os.path.join(workdir, "run_neg")
    cp = subprocess.run([CC, *CFLAGS, "-o", exe, neg_src, harness, *LDLIBS],
                        capture_output=True, text=True)
    if cp.returncode != 0:
        return False, f"negative compile failed: {cp.stderr[:500]}"
    try:
        rp = subprocess.run([exe], capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return True, "negative timed out"
    if rp.returncode != 0:
        return True, f"negative run failed rc={rp.returncode} (counts as failure)"
    parsed = []
    for b in rp.stdout.split("CASE ")[1:]:
        toks = b.split()[1:]
        vals = []
        for t in toks:
            try:
                vals.append(float(t))
            except ValueError:
                vals.append(NAN)
        parsed.append(vals)
    bad = 0
    first = ""
    worst = 0.0
    for ci, (case, got) in enumerate(zip(q.cases, parsed)):
        for oi, ((exp, rtol, atol), g) in enumerate(zip(case.expected, got)):
            if not compare(g, exp, rtol, atol):
                bad += 1
                if not first:
                    first = f"case {ci} out {oi}: {g!r} vs {exp!r}"
            elif exp != 0 and abs(exp) > 1e-9 and math.isfinite(exp):
                worst = max(worst, abs(g - exp) / abs(exp))
    if bad:
        return True, f"{bad} mismatches; first {first}; worst passing relerr {worst:.3g}"
    return False, f"naive passed every case (worst relerr {worst:.3g})"


# --------------------------------------------------------------------------
# Q06 exact-lag autocovariance
# --------------------------------------------------------------------------
def q06_cases() -> list[Case]:
    rng = np.random.default_rng(6)
    cases = []

    def add(t, x, L):
        n = len(t)
        exp = []
        if n == 0:
            exp = [(0.0, 0.0, 0.0)] * (L+1)
            exp_c = [(0.0, 0.0, 0.0)] * (L+1)
        else:
            r0 = math.fsum(v*v for v in x)/n
            exp = [(r0, 1e-12, 0.0)]
            exp_c = [(float(n), 0.0, 0.0)]
            for k in range(1, L+1):
                j = 0
                prods = []
                c = 0
                for i in range(n):
                    if j < i+1:
                        j = i+1
                    while j < n and t[j]-t[i] < k:
                        j += 1
                    jj = j
                    while jj < n and t[jj]-t[i] == k:
                        prods.append(x[i]*x[jj])
                        c += 1
                        jj += 1
                rk = math.fsum(prods)/c if c else 0.0
                exp.append((rk, 1e-12, 0.0))
                exp_c.append((float(c), 0.0, 0.0))
        cases.append(Case({"t": t, "x": x, "n": n, "L": L}, exp + exp_c))

    add([], [], 4)
    add([5], [3.0], 4)
    add([0, 0, 1, 1, 2, 5], [1.0, -2.0, 4.0, 0.5, -3.0, 2.0], 6)
    t = sorted(rng.integers(0, 300, size=200).tolist())
    add(t, list(rng.normal(size=200)), 10)
    t = [i*2 + (i % 3) for i in range(20000)]
    add(t, [1e100*math.sin(0.01*i) for i in range(20000)], 64)
    t = list(range(1000))
    add(t, [1e100*(1.0 if i % 2 else -1.0) for i in range(1000)], 3)
    return cases


def q06_emit(ci, case):
    d = case.args
    L = d["L"]
    decls = carr(f"t{ci}", d["t"], "int") + carr(f"x{ci}", d["x"])
    body = [f"double r{ci}[{L+1}];",
            f"long long cnt{ci}[{L+1}];",
            f"lag_cov(t{ci}, x{ci}, {d['n']}, {L}, r{ci}, cnt{ci});",
            *(f'printf("%.17g\\n", r{ci}[{k}]);' for k in range(L+1)),
            *(f'printf("%lld\\n", cnt{ci}[{k}]);' for k in range(L+1))]
    return decls, body


Q06_NEG = r"""
#include <math.h>
void lag_cov(const int *t, const double *x, int n, int L, double *r, long long *cnt) {
    for(int k=0;k<=L;k++){r[k]=0;cnt[k]=0;}
    if(n<=0) return;
    double ss=0; for(int i=0;i<n;i++) ss+=x[i]*x[i];
    r[0]=ss/n; cnt[0]=n;
    for(int k=1;k<=L;k++){
        double s=0; long long c=0;
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(t[j]-t[i]==k){s+=x[i]*x[j];c++;}
        cnt[k]=c; r[k]= c ? s/n : 0.0;   /* wrong divisor */
    }
}
"""

# --------------------------------------------------------------------------
# Q07 positive band excess
# --------------------------------------------------------------------------
def q07_cases() -> list[Case]:
    freqs = [0.01, 0.02, 0.035, 0.05, 0.08, 0.13, 0.21]
    po = [0.2, 0.5, 0.1, 0.9, 0.4, 0.7, 0.3]
    pn = [0.1, 0.8, 0.4, 0.2, 0.9, 0.1, 0.6]
    cases = []

    def add(f, a, b, s, e):
        m = len(f)
        if s < 0 or e > m or e-s < 2 or not (f[e-1] > f[s]):
            exp = NAN
        else:
            d = [max(a[k]-b[k], 0.0) for k in range(s, e)]
            area = math.fsum(0.5*(d[k-s]+d[k-s+1])*(f[k+1]-f[k]) for k in range(s, e-1))
            exp = area/(f[e-1]-f[s])
        cases.append(Case({"f": f, "po": a, "pn": b, "m": m, "s": s, "e": e},
                          [(exp, 1e-12, 1e-15)]))

    add(freqs, po, pn, 0, 7)
    add(freqs, [0.0]*7, [1.0]*7, 0, 7)
    add(freqs, po, pn, 2, 4)
    add(freqs, po, pn, -1, 4)
    add(freqs, po, pn, 0, 9)
    add(freqs, po, pn, 5, 5)
    f2 = [1.0, 1.0, 2.0, 3.0]
    add(f2, [1.0, 2.0, 3.0, 4.0], [0.0]*4, 0, 4)
    return cases


def q07_emit(ci, case):
    d = case.args
    decls = (carr(f"f{ci}", d["f"]) + carr(f"a{ci}", d["po"])
             + carr(f"b{ci}", d["pn"]))
    body = [f"double v = band_excess(f{ci}, a{ci}, b{ci}, {d['m']}, {d['s']}, {d['e']});",
            'printf("%.17g\\n", v);']
    return decls, body


Q07_NEG = r"""
#include <math.h>
double band_excess(const double *freq, const double *po, const double *pn, int m, int s, int e) {
    if (s < 0 || e > m || e-s < 2) return NAN;
    double area=0;
    for(int k=s;k<e-1;k++)
        area += 0.5*((po[k]-pn[k])+(po[k+1]-pn[k+1]))*(freq[k+1]-freq[k]);
    return area/(freq[e-1]-freq[s]);
}
"""

# --------------------------------------------------------------------------
# Q08 spectral centroid
# --------------------------------------------------------------------------
def q08_cases() -> list[Case]:
    cases = []

    def add(f, po, pn, s, e):
        m = len(f)
        if s < 0 or e > m or e-s < 2 or not (f[e-1] > f[s]) or f[s] <= 0:
            exp, sp = NAN, NAN
        else:
            w = [max(po[k]-pn[k], 0.0) for k in range(s, e)]
            ws = math.fsum(w)
            if ws <= 1e-10:
                exp, sp = NAN, NAN
            else:
                T = [1.0/f[k] for k in range(s, e)]
                tc = math.fsum(w[i]*T[i] for i in range(len(w)))/ws
                var = math.fsum(w[i]*(T[i]-tc)**2 for i in range(len(w)))/ws
                exp, sp = tc, math.sqrt(max(0.0, var))
        cases.append(Case({"f": f, "po": po, "pn": pn, "m": m, "s": s, "e": e},
                          [(exp, 1e-10, 1e-12),
                           (sp, 1e-10, 1e-12*max(1.0, abs(exp) if math.isfinite(exp) else 1.0))]))

    f = [0.02, 0.03, 0.05, 0.07, 0.1, 0.14, 0.2]
    add(f, [1, 2, 4, 8, 4, 2, 1], [0]*7, 0, 7)
    add(f, [1, 2, 4, 8, 4, 2, 1], [1, 2, 4, 8, 4, 2, 1], 0, 7)
    add(f, [0, 0, 3, 0, 0, 0, 0], [0]*7, 0, 7)
    add(f, [1, 2, 4, 8, 4, 2, 1], [0]*7, 6, 6)
    add(f, [1, 2, 4, 8, 4, 2, 1], [0]*7, -1, 5)
    # huge periods, one-day spread: one-pass E[T^2]-mean^2 loses all bits
    f2 = [1.0/(1e9 - k*0.37) for k in range(9)]
    po2 = [1.0 + 0.1*k for k in range(9)]
    add(f2, po2, [0.0]*9, 0, 9)
    return cases


def q08_emit(ci, case):
    d = case.args
    decls = (carr(f"f{ci}", d["f"]) + carr(f"a{ci}", d["po"])
             + carr(f"b{ci}", d["pn"]))
    body = [f"double sp{ci} = 0.0;",
            f"double v = spectral_centroid(f{ci}, a{ci}, b{ci}, {d['m']}, {d['s']}, {d['e']}, &sp{ci});",
            'printf("%.17g\\n", v);',
            f'printf("%.17g\\n", sp{ci});']
    return decls, body


Q08_NEG = r"""
#include <math.h>
double spectral_centroid(const double *freq, const double *po, const double *pn,
                         int m, int s, int e, double *spread) {
    *spread=NAN;
    if(s<0||e>m||e-s<2) return NAN;
    double ws=0,wt=0,wt2=0;
    for(int k=s;k<e;k++){
        double w=po[k]-pn[k]; if(w<0) w=0;
        double T=1.0/freq[k]; ws+=w; wt+=w*T; wt2+=w*T*T;
    }
    if(!(ws>1e-10)) return NAN;
    double tc=wt/ws;
    *spread=sqrt(fmax(0.0, wt2/ws - tc*tc));   /* catastrophic cancellation */
    return tc;
}
"""

def q01_cases() -> list[Case]:
    rng = np.random.default_rng(1)
    cases = []
    specs = [
        dict(P=[2.0, 0.3, -0.2, 0.3, 1.5, 0.1, -0.2, 0.1, 0.8],
             c=0.8, s=0.6, a=0.9, qo=0.05, qa=0.02, r=0.3),
        dict(P=[0.4, 0.0, 5.0, 0.0, 0.4, -3.0, 5.0, -3.0, 2.0],
             c=0.0, s=1.0, a=1.0, qo=0.0, qa=0.0, r=0.0),
        dict(P=[1.0, -0.5, 0.25, -0.5, 2.0, 0.4, 0.25, 0.4, 3.0],
             c=1.0, s=0.0, a=0.5, qo=0.1, qa=0.3, r=1.0),
        dict(P=[1e150, -2e149, 3e149, -2e149, 2e150, 1e149, 3e149, 1e149, 4e150],
             c=0.6, s=0.8, a=0.99, qo=1e149, qa=2e149, r=1e148),
        dict(P=[1e-150, 1e-151, -1e-151, 1e-151, 2e-150, 1e-152, -1e-151, 1e-152, 3e-150],
             c=0.28, s=0.96, a=0.7, qo=1e-151, qa=2e-151, r=1e-152),
        dict(P=[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
             c=1.0, s=0.0, a=0.0, qo=0.0, qa=0.0, r=1e-9),
        # P1 tuned so S ~ 0.5 while max|P| ~ 1e6: the 1e-13*max|P| floor
        # carries the case; pure relative 1e-12 is unmeetable at this
        # cancellation (valid evaluation orders differ by ~1e-10 absolute)
        dict(P=[1e6, (1e6 - 0.5)/0.96, 0.0, (1e6 - 0.5)/0.96, 1e6, 0.0,
                0.0, 0.0, 0.0],
             c=0.8, s=0.6, a=1.0, qo=0.0, qa=0.0, r=0.0),
    ]
    for sp in specs:
        P = sp["P"]; c, s, a = sp["c"], sp["s"], sp["a"]
        qo, qa, r = sp["qo"], sp["qa"], sp["r"]
        q00 = c*c*P[0] - 2*c*s*P[1] + s*s*P[4] + qo
        q02 = a*(c*P[2] - s*P[5])
        q22 = a*a*P[8] + qa
        S = q00 + 2*q02 + q22 + r
        scale = max(abs(x) for x in P)
        cases.append(Case(sp, [(S, 1e-12, 1e-13*scale)]))
    return cases


def q01_emit(ci: int, case: Case) -> tuple[list[str], list[str]]:
    d = case.args
    decls = carr(f"P{ci}", d["P"])
    call = (f"double s = osc_predict(P{ci}, {flit(d['c'])}, {flit(d['s'])}, "
            f"{flit(d['a'])}, {flit(d['qo'])}, {flit(d['qa'])}, {flit(d['r'])});\n"
            f"printf(\"%.17g\\n\", s);")
    return decls, call.split("\n")


Q01_NEG = r"""
#include <math.h>
double osc_predict(const double *P, double c, double s, double a,
                   double q_osc, double q_ar, double r) {
    (void)a; (void)q_ar;
    double cc=c*c, ss=s*s;
    double q00=cc*P[0]-2*c*s*P[1]+ss*P[4]+q_osc;
    return q00 + P[8] + r;
}
"""

# --------------------------------------------------------------------------
# Q09 smallest symmetric eigenvalue
# --------------------------------------------------------------------------
def q09_cases() -> list[Case]:
    rng = np.random.default_rng(9)
    mats = []
    mats.append(np.diag([2.0, -5.0, 3.0]))
    mats.append(3.0*np.eye(3))
    A = rng.normal(size=(3, 3)); mats.append((A + A.T)/2)
    mats.append(1e-20*np.array([[1.0, 2.0, 0.0], [2.0, 1.0, 0.0], [0.0, 0.0, 1.0]]))
    mats.append(1e150*np.array([[1.0, 2.0, 0.0], [2.0, 1.0, 0.0], [0.0, 0.0, 1.0]]))
    u = np.array([1.0, 2.0, -3.0]); mats.append(np.outer(u, u))
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    mats.append(Q @ np.diag([-1.0, 2.0, 5.0]) @ Q.T)
    mats.append(np.zeros((3, 3)))
    mats.append(np.diag([1e-150, 2e-150, 3e-150]))
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    mats.append(Q @ np.diag([0.5, 0.5, 4.0]) @ Q.T)
    # nearly degenerate pairs at the minimum, a pair at the maximum, and a
    # nearly singular well-separated minimum; for these the old tiered rule
    # (pure relative 1e-12) is unachievable, the absolute floor carries them
    for g in (1e-7, 1e-9, 1e-10):
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        mats.append(Q @ np.diag([1.0, 1.0 + g, 3.0]) @ Q.T)
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    mats.append(Q @ np.diag([1.0, 2.0, 2.0 + 1e-10]) @ Q.T)
    Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    mats.append(Q @ np.diag([1e-10, 1.0, 2.0]) @ Q.T)
    cases = []
    for A in mats:
        A = np.asarray(A, dtype=float)
        A = (A + A.T)/2
        ev = np.linalg.eigvalsh(A)
        emin = float(ev[0])
        scale = float(np.max(np.abs(A))) if A.size else 0.0
        cases.append(Case({"A": A.ravel().tolist()},
                          [(emin, 1e-12, 1e-13*scale)]))
    return cases


def q09_emit(ci, case):
    decls = carr(f"A{ci}", case.args["A"])
    body = [f"double v = mineig3(A{ci});", 'printf("%.17g\\n", v);']
    return decls, body


Q09_NEG = r"""
#include <math.h>
double mineig3(const double *P) {
    const double p1=P[1]*P[1]+P[2]*P[2]+P[5]*P[5];
    if (p1 <= 1e-30) return fmin(P[0],fmin(P[4],P[8]));   /* absolute test */
    double q=(P[0]+P[4]+P[8])/3.0;
    double d0=P[0]-q,d1=P[4]-q,d2=P[8]-q;
    double p2=d0*d0+d1*d1+d2*d2+2*p1, p=sqrt(p2/6.0);
    double ip=1.0/p, b00=d0*ip,b11=d1*ip,b22=d2*ip,b01=P[1]*ip,b02=P[2]*ip,b12=P[5]*ip;
    double det=b00*(b11*b22-b12*b12)-b01*(b01*b22-b12*b02)+b02*(b01*b12-b11*b02);
    double r=fmax(-1.0,fmin(1.0,0.5*det)), phi=acos(r)/3.0;
    double e0=q+2.0*p*cos(phi), e2=q+2.0*p*cos(phi+2.0943951023931953);
    return fmin(e0,fmin(3.0*q-e0-e2,e2));
}
"""

# --------------------------------------------------------------------------
# Q10 Blackman-Tukey power
# --------------------------------------------------------------------------
def q10_cases() -> list[Case]:
    rng = np.random.default_rng(10)
    cases = []

    def add(t, x, L, f):
        n = len(t)
        if n <= 1:
            p = 0.0
        else:
            scale = max(abs(v) for v in x)
            if scale == 0:
                p = 0.0
            else:
                r0 = math.fsum((v/scale)**2 for v in x)/n
                bt = r0
                for k in range(1, L+1):
                    j = 0
                    prods = []
                    c = 0
                    for i in range(n):
                        if j < i+1: j = i+1
                        while j < n and t[j]-t[i] < k: j += 1
                        jj = j
                        while jj < n and t[jj]-t[i] == k:
                            prods.append((x[i]/scale)*(x[jj]/scale)); c += 1; jj += 1
                    if c:
                        rk = math.fsum(prods)/c
                        w = max(1.0 - k/L, 0.0)
                        bt += 2*w*rk*math.cos(2*math.pi*f*k)
                p = max(0.0, bt/r0)
        cases.append(Case({"t": t, "x": x, "n": n, "L": L, "f": f},
                          [(p, 1e-10, 1e-11)]))

    add([], [], 5, 0.1)
    add([0], [2.0], 5, 0.1)
    add(list(range(100)), [3.0]*100, 20, 0.1)
    add(list(range(40)), [(-1.0)**i for i in range(40)], 5, 0.5)
    t = sorted(rng.integers(0, 800, size=500).tolist())
    add(t, list(rng.normal(size=500)), 30, 0.07)
    add(list(range(200)), [1e150*math.sin(0.1*i) for i in range(200)], 10, 0.03)
    add(list(range(50)), [math.cos(0.2*i) for i in range(50)], 1, 0.0)
    add([0, 1, 1, 2, 5, 5, 9], [1.0, -2.0, 3.0, 0.5, 2.5, -1.0, 4.0], 9, 0.2)
    # even L with f tuned so the Bartlett sum nearly cancels r0 (p ~ 9.5e-8):
    # the residue is implementation-order dependent at ~1e-15 absolute, so
    # pure relative 1e-10 is unmeetable; pins the 1e-11 absolute floor
    add(list(range(40)), [(-1.0)**i for i in range(40)], 6, 4e-5)
    return cases


def q10_emit(ci, case):
    d = case.args
    decls = carr(f"t{ci}", d["t"], "int") + carr(f"x{ci}", d["x"])
    body = [f"double p = bt_power(t{ci}, x{ci}, {d['n']}, {d['L']}, {flit(d['f'])});",
            'printf("%.17g\\n", p);']
    return decls, body


Q10_NEG = r"""
#include <math.h>
double bt_power(const int *t, const double *x, int n, int L, double f) {
    if(n<=1||L<1) return 0.0;
    double r0=0; for(int i=0;i<n;i++) r0+=x[i]*x[i]; r0/=n;
    if(!(r0>0)) return 0.0;
    double bt=r0;
    for(int k=1;k<=L;k++){
        double s=0; long long c=0;
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(t[j]-t[i]==k){s+=x[i]*x[j];c++;}
        if(c) bt += 2.0*(1.0-(double)k/L)*(s/n)*cos(6.283185307179586*f*k);
    }
    return bt/r0;                 /* pair sums divided by n, no clamp */
}
"""

# --------------------------------------------------------------------------
# Q11 amplitude and coherent phase
# --------------------------------------------------------------------------
def q11_cases() -> list[Case]:
    rng = np.random.default_rng(11)
    cases = []

    def add(t, c, s, T):
        n = len(t)
        if n == 0:
            out = [NAN]*4
        else:
            amps = [math.hypot(c[i], s[i]) for i in range(n)]
            amax = max(amps)
            if amax > 0:
                an = [a/amax for a in amps]
                mean = math.fsum(an)/n
                var = math.fsum((a-mean)**2 for a in an)/n
                mean_a = mean*amax
                cv = (math.sqrt(max(0.0, var))/mean) if mean_a > 1e-12 else 0.0
            else:
                mean_a, cv = 0.0, 0.0
            suma = math.fsum(amps)
            sc = math.fsum(c[i]*math.cos(2*math.pi*math.fmod(t[i], T)/T)
                           + s[i]*math.sin(2*math.pi*math.fmod(t[i], T)/T) for i in range(n))
            ss = math.fsum(s[i]*math.cos(2*math.pi*math.fmod(t[i], T)/T)
                           - c[i]*math.sin(2*math.pi*math.fmod(t[i], T)/T) for i in range(n))
            if suma > 0:
                ph = math.atan2(ss, sc)
                conc = min(1.0, max(0.0, math.hypot(sc, ss)/suma))
            else:
                ph = NAN; conc = NAN
            out = [mean_a, cv, ph, conc]
        cases.append(Case({"t": t, "c": c, "s": s, "n": n, "T": T},
                          [(out[0], 1e-10, 1e-12), (out[1], 1e-10, 1e-12),
                           (out[2], 0.0, 1e-12), (out[3], 1e-10, 1e-12)]))

    add([], [], [], 7.0)
    T = 7.0; phi = 0.4; A = 2.0
    t = list(range(101))
    add(t, [A*math.cos(2*math.pi*ti/T+phi) for ti in t],
        [A*math.sin(2*math.pi*ti/T+phi) for ti in t], T)
    t = list(range(60))
    amps = [1.0 + 0.3*math.sin(0.1*i) for i in range(60)]
    phs = [0.2 + 0.05*math.sin(0.07*i) for i in range(60)]
    add(t, [amps[i]*math.cos(2*math.pi*i/11+phs[i]) for i in range(60)],
        [amps[i]*math.sin(2*math.pi*i/11+phs[i]) for i in range(60)], 11.0)
    add(list(range(10)), [1e154]*10, [1e154]*10, 7.0)
    a = 1e154
    add(list(range(10)), [a*(1+1e-4*(i % 2)) for i in range(10)],
        [a*(1+1e-4*(i % 2)) for i in range(10)], 7.0)
    add([1e9 + i for i in range(50)],
        [1.5*math.cos(2*math.pi*i/30+3.0) for i in range(50)],
        [1.5*math.sin(2*math.pi*i/30+3.0) for i in range(50)], 30.0)
    add([0, 1, 2], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 4.0)
    return cases


def q11_emit(ci, case):
    d = case.args
    decls = carr(f"t{ci}", d["t"]) + carr(f"c{ci}", d["c"]) + carr(f"s{ci}", d["s"])
    body = [f"double out{ci}[4];",
            f"amp_phase(t{ci}, c{ci}, s{ci}, {d['n']}, {flit(d['T'])}, out{ci});",
            *(f'printf("%.17g\\n", out{ci}[{k}]);' for k in range(4))]
    return decls, body


Q11_NEG = r"""
#include <math.h>
void amp_phase(const double *t, const double *c, const double *s, int n, double T, double out[4]) {
    if(n<=0){out[0]=out[1]=out[2]=out[3]=NAN;return;}
    double sa=0,s2=0;
    for(int i=0;i<n;i++){double a=sqrt(c[i]*c[i]+s[i]*s[i]); sa+=a; s2+=a*a;}
    double mean=sa/n;
    out[0]=mean;
    out[1]= mean>1e-12 ? sqrt(fmax(0.0,s2/n-mean*mean))/mean : 0.0;
    double sc=0,ss=0,w=6.283185307179586/T;
    for(int i=0;i<n;i++){double th=w*fmod(t[i],T); sc+=c[i]*cos(th)+s[i]*sin(th); ss+=s[i]*cos(th)-c[i]*sin(th);}
    out[2]=atan2(ss,sc);
    out[3]=fmin(1.0,hypot(sc,ss)/sa);
}
"""

# --------------------------------------------------------------------------
# Q12 Kalman prior recovery
# --------------------------------------------------------------------------
def q12_cases() -> list[Case]:
    import mpmath as mp
    mp.mp.dps = 80
    cases = []

    def add(m, P, y, R):
        if (not all(math.isfinite(v) for v in (m, P, y, R))
                or not (R > 0) or P < 0 or not (P < R)):
            out = [NAN, NAN]
        else:
            # high-precision recovery from the exact stored doubles
            mh, Ph, yh, Rh = (mp.mpf(v) for v in (m, P, y, R))
            d = Rh - Ph
            out = [float(mh + Ph*(mh-yh)/d), float(Ph*Rh/d)]
        cases.append(Case({"m": m, "P": P, "y": y, "R": R},
                          [(out[0], 1e-9, 1e-9*(abs(out[0])+abs(m)+abs(y))),
                           (out[1], 1e-9, 1e-9*max(1.0, abs(out[1])))]
                          if math.isfinite(out[0]) and math.isfinite(out[1])
                          else [(NAN, 0, 0), (NAN, 0, 0)]))

    add(1.0, 0.5, 2.0, 1.0)
    add(3.0, 0.0, 7.0, 2.0)
    for delta in (1e-3, 1e-6, 1e-9, 1e-12):
        R = 1.3
        P = R*(1-delta)
        m0 = 3.0
        y = 7.0
        m = m0 + (P/R)*(y-m0)
        add(m, P, y, R)
    add(1.0, 1.0, 2.0, 1.0)
    add(1.0, -0.1, 2.0, 1.0)
    add(1e150, 5e149, -2e150, 1e150)
    add(NAN, 0.5, 1.0, 1.0)
    add(1.0, 0.5, 2.0, 0.0)
    return cases


def q12_emit(ci, case):
    d = case.args
    body = [f"double m0{ci}, P0{ci};",
            f"kalman_downdate({flit(d['m'])}, {flit(d['P'])}, {flit(d['y'])}, {flit(d['R'])}, &m0{ci}, &P0{ci});",
            f'printf("%.17g\\n", m0{ci});',
            f'printf("%.17g\\n", P0{ci});']
    return [], body


Q12_NEG = r"""
#include <math.h>
void kalman_downdate(double m, double P, double y, double R, double *m0, double *P0) {
    if(!(R>0)||P<0||!(P<R)){*m0=NAN;*P0=NAN;return;}
    double K=P/R;
    *P0=P/(1.0-K);
    *m0=(m-K*y)/(1.0-K);       /* two cancellations as K -> 1 */
}
"""

# --------------------------------------------------------------------------
# Q13 moving-window covariance
# --------------------------------------------------------------------------
def q13_cases() -> list[Case]:
    rng = np.random.default_rng(13)
    cases = []

    def add(x, y, w):
        n = len(x)
        covs = []
        atols = []
        if n >= w and w >= 2:
            ox, oy = x[0], y[0]
            for s in range(n-w+1):
                xs = [v-ox for v in x[s:s+w]]
                ys = [v-oy for v in y[s:s+w]]
                mx = math.fsum(xs)/w
                my = math.fsum(ys)/w
                c = math.fsum((xs[i]-mx)*(ys[i]-my) for i in range(w))/(w-1)
                covs.append(c)
                lscale = max(abs(v) for v in xs)*max(abs(v) for v in ys)
                atols.append(1e-12*max(1e-300, lscale))
        cases.append(Case({"x": x, "y": y, "n": n, "w": w},
                          [(float(len(covs)), 0.0, 0.0)]
                          + [(c, 1e-9, a) for c, a in zip(covs, atols)]))

    add([], [], 2)
    add(list(range(5)), list(range(5)), 6)
    add(list(range(5)), list(range(5)), 1)
    add([1.0, 2.0, 3.0, 4.0, 6.0], [2.0, 1.0, 5.0, 7.0, 0.0], 2)
    off = 1e9
    add([off + 1e-3*math.sin(0.1*i) for i in range(200)],
        [off + 1e-3*math.cos(0.07*i) for i in range(200)], 10)
    add([off + 1e-3*math.sin(0.01*i) for i in range(5000)],
        [off + 1e-3*math.cos(0.013*i) + 1e-4 for i in range(5000)], 64)
    add([2.0]*30, [5.0]*30, 5)
    add([1e150 + 1e140*math.sin(i) for i in range(20)],
        [1e150 + 1e140*math.cos(i) for i in range(20)], 3)
    add([1.0, 3.0, 2.0, 8.0], [4.0, -1.0, 0.5, 2.0], 3)
    # near-zero window covariances with O(1e-3) window spreads: pins the
    # absolute floor, a pure-relative contract is unmeetable on these windows
    add([off + 1e-3*math.sin(0.7*i) for i in range(200)],
        [off + 1e-3*math.sin(0.7*i + math.pi/2) for i in range(200)], 2)
    # y revisits its start phase, collapsing the local product scale while
    # the rolling state still carries noise from O(n) past slides: pins the
    # periodic state rebuild (without it 18 windows violate the floor)
    add([off + 1e-3*math.sin(0.013*i) for i in range(5000)],
        [off + 1e-3*math.cos(0.011*i) for i in range(5000)], 3)
    return cases


def q13_emit(ci, case):
    d = case.args
    n, w = d["n"], d["w"]
    nmax = max(1, n-w+1)
    decls = carr(f"px{ci}", d["x"]) + carr(f"py{ci}", d["y"])
    body = [f"double cov{ci}[{nmax}];",
            f"int nr = sliding_cov(px{ci}, py{ci}, {n}, {w}, cov{ci});",
            'printf("%d\\n", nr);',
            f"for (int i = 0; i < nr; ++i) printf(\"%.17g\\n\", cov{ci}[i]);"]
    return decls, body


Q13_NEG = r"""
#include <math.h>
int sliding_cov(const double *x, const double *y, int n, int w, double *cov) {
    if(n<w||w<2) return 0;
    int out=0;
    for(int s=0;s+w<=n;s++){
        double sx=0,sy=0,sxy=0,sxx=0,syy=0;
        for(int i=s;i<s+w;i++){sx+=x[i];sy+=y[i];sxy+=x[i]*y[i];sxx+=x[i]*x[i];syy+=y[i]*y[i];}
        double d=w;
        cov[out++]=(sxy-sx*sy/d)/(d-1);   /* raw sums, offset cancels badly */
    }
    return out;
}
"""

# --------------------------------------------------------------------------
# Q14 short-lag supplier weight
# --------------------------------------------------------------------------
def q14_cases() -> list[Case]:
    rng = np.random.default_rng(14)
    cases = []

    def var_ddof1(v):
        # a sample variance with divisor count-1 exists from three
        # standardized pairs up, per the spec
        if len(v) < 3:
            return NAN
        m = math.fsum(v)/len(v)
        return math.fsum((z-m)**2 for z in v)/(len(v)-1)

    def add(t, s, e):
        n = len(t)
        both = [i for i in range(n) if math.isfinite(s[i]) and math.isfinite(e[i])]
        de = []; diff = []
        for a, b in zip(both, both[1:]):
            dt = t[b]-t[a]
            if 1 <= dt <= 3:
                sc = math.sqrt(dt)
                dsv = (s[b]-s[a])/sc
                dev = (e[b]-e[a])/sc
                de.append(dev); diff.append(dev-dsv)
        out = 0.5
        main = False
        if len(diff) >= 5:
            vd = var_ddof1(diff)
            if math.isfinite(vd) and vd > 1e-10:
                md = math.fsum(diff)/len(diff)
                mde = math.fsum(de)/len(de)
                cv = math.fsum((de[i]-mde)*(diff[i]-md) for i in range(len(de)))/(len(de)-1)
                out = min(1.0, max(0.0, cv/vd))
                main = True
        if not main:
            # the spec's fallback runs whenever the main branch does not
            # fire, including five or more pairs with var(diff) <= 1e-10
            vs = ve = NAN
            for li, lane in enumerate((s, e)):
                vals = [i for i in range(n) if math.isfinite(lane[i])]
                dv = []
                for a, b in zip(vals, vals[1:]):
                    dt = t[b]-t[a]
                    if 1 <= dt <= 3:
                        dv.append((lane[b]-lane[a])/math.sqrt(dt))
                v = var_ddof1(dv)
                if li == 0:
                    vs = v
                else:
                    ve = v
            if math.isfinite(vs) and math.isfinite(ve) and vs+ve > 1e-10:
                out = min(1.0, max(0.0, ve/(vs+ve)))
        cases.append(Case({"t": t, "s": s, "e": e, "n": n}, [(out, 0.0, 1e-10)]))

    add([], [], [])
    t = list(range(201)); off = 1e7
    ns = rng.normal(scale=1.0, size=201); ne = rng.normal(scale=2.0, size=201)
    add(t, [off+1.0*v for v in ns], [off+1.0*v for v in ne])
    ne2 = rng.normal(scale=10.0, size=201)
    add(t, [off+v for v in ns], [off+v for v in ne2])
    ne3 = rng.normal(scale=0.1, size=201)
    add(t, [off+v for v in ns], [off+v for v in ne3])
    # sparse overlap: both observed only every sixth day
    s2 = [off + 0.5*math.sin(0.1*i) for i in range(200)]
    e2 = [off + 0.7*math.cos(0.13*i) for i in range(200)]
    for i in range(200):
        if i % 6 != 0:
            e2[i] = NAN
    add(list(range(200)), s2, e2)
    # identical series -> both-branch variance zero -> fallback 0.5
    z = [off + 0.3*math.sin(0.05*i) for i in range(80)]
    add(list(range(80)), z, z)
    # varied gaps 1..3: the sqrt(dt) standardization is essential
    tg = [0]
    for _ in range(300):
        tg.append(tg[-1] + int(rng.integers(1, 5)))
    sv = []; ev = []
    cs = ce = 0.0
    for _ in range(len(tg)):
        cs += rng.normal(); ce += 2.0*rng.normal()
        sv.append(off + cs); ev.append(off + ce)
    add(tg, sv, ev)
    # duplicate days with zero gap: excluded
    add([0, 0, 1, 1, 2, 2, 3, 3, 4, 4],
        [off+0.0, off+0.1, off+0.2, off+0.3, off+0.4,
         off+0.5, off+0.6, off+0.7, off+0.8, off+0.9],
        [off+0.0, off-0.1, off+0.3, off+0.0, off+0.2,
         off-0.2, off+0.1, off+0.4, off-0.1, off+0.2])
    # pins the fallback gating: 29 both-pairs with a 1e-5 gain mismatch
    # between lockstep series gives var(diff) ~ 1e-11, so the main branch
    # does not fire and the fallback weight differs from 0.5 by 5e-6
    xa = [0.5*math.sin(0.9*i) + 0.1*i for i in range(30)]
    add(list(range(30)), list(xa), [(1.0 + 1e-5)*v + 3.0 for v in xa])
    # pins the three-pair floor in the fallback: each lane has exactly two
    # standardized diffs, both lane variances are undefined, weight 0.5
    add([0, 1, 2], [0.0, 1.0, 3.0], [0.0, 0.1, 0.2])
    add([0, 5, 10, 20], [1.0, 2.0, 3.0, 4.0], [2.0, 3.0, 4.0, 5.0])
    return cases


def q14_emit(ci, case):
    d = case.args
    decls = (carr(f"t{ci}", d["t"], "int") + carr(f"s{ci}", d["s"])
             + carr(f"e{ci}", d["e"]))
    body = [f"double w = supplier_weight(t{ci}, s{ci}, e{ci}, {d['n']});",
            'printf("%.17g\\n", w);']
    return decls, body


Q14_NEG = r"""
#include <math.h>
double supplier_weight(const int *t, const double *s, const double *e, int n) {
    /* no sqrt(dt) standardization, no clip, no fallback distinction */
    int prev=-1; double mde=0,mdf=0,m2f=0,c=0; long long k=0;
    for(int i=0;i<n;i++){
        if(!isfinite(s[i])||!isfinite(e[i])) continue;
        if(prev>=0){
            long long dt=(long long)t[i]-t[prev];
            if(dt>=1&&dt<=3){
                double ds=s[i]-s[prev], de=e[i]-e[prev];
                double df=de-ds; k++;
                double ad=de-mde; mde+=ad/k;
                double bd=df-mdf; mdf+=bd/k; m2f+=bd*(df-mdf); c+=ad*(df-mdf);
            }
        }
        prev=i;
    }
    if(k<5) return 0.5;
    return (c/k)/(m2f/k);      /* ddof=0 */
}
"""

# --------------------------------------------------------------------------
# Q15 scalar RTS smoothing
# --------------------------------------------------------------------------
def q15_cases() -> list[Case]:
    cases = []

    def smooth(mf, Pf, gap, phi, q):
        n = len(mf)
        ms = [0.0]*n
        if n == 0:
            return ms
        ms[-1] = mf[-1]
        for k in range(n-2, -1, -1):
            a = phi**gap[k+1] if phi > 0 else (1.0 if gap[k+1] == 0 else 0.0)
            b = 1.0 - a*a if phi > 0 else (0.0 if gap[k+1] == 0 else 1.0)
            pp = a*a*Pf[k] + q*b
            J = a*Pf[k]/pp if pp > 0 else 0.0
            ms[k] = mf[k] + J*(ms[k+1] - a*mf[k])
        return ms

    def add(mf, Pf, gap, phi, q):
        ms = smooth(mf, Pf, gap, phi, q)
        scale = max([abs(v) for v in mf] + [1.0])
        cases.append(Case({"mf": mf, "Pf": Pf, "gap": gap, "n": len(mf),
                           "phi": phi, "q": q},
                          [(v, 1e-11, 1e-12*scale) for v in ms]))

    add([], [], [], 0.9, 0.1)
    add([5.0], [1.0], [0], 0.9, 0.1)
    add([5.0]*50, [1.0]*50, [0]+[1]*49, 0.9, 0.1)
    rng = np.random.default_rng(15)
    n = 300
    gaps = [0] + rng.integers(1, 6, size=n-1).tolist()
    phi, q, r = 0.93, 0.2, 1.0
    mf = [0.0]*n; Pf = [0.0]*n; m = 0.0; P = 1.0
    y = rng.normal(size=n)
    for k in range(n):
        if k == 0:
            mp, pp = 0.0, P
        else:
            a = phi**gaps[k]
            mp = a*m
            pp = a*a*P + q*(1-a*a)
        S = pp + r
        K = pp/S
        m = mp + K*(y[k]-mp)
        P = (1-K)*pp
        mf[k] = m; Pf[k] = P
    add(mf, Pf, gaps, phi, q)
    add([3.0]*40, [0.5]*40, [0]+[1000000000]*39, 1-1e-12, 1e-3)
    add([2.0, -1.0, 4.0, 0.0], [0.3, 0.7, 0.1, 1.2], [0, 0, 1, 0], 0.0, 0.4)
    add([1.0, 2.0, 3.0], [0.0, 0.0, 0.0], [0, 1, 1], 0.8, 0.5)
    add([1e150, -2e150, 5e149], [1e140, 2e140, 3e140], [0, 1, 2], 0.99, 1e139)
    return cases


def q15_emit(ci, case):
    d = case.args
    n = d["n"]
    decls = (carr(f"mf{ci}", d["mf"]) + carr(f"Pf{ci}", d["Pf"])
             + carr(f"g{ci}", d["gap"], "int"))
    body = [f"double ms{ci}[{max(1,n)}];",
            f"rts1(mf{ci}, Pf{ci}, g{ci}, {n}, {flit(d['phi'])}, {flit(d['q'])}, ms{ci});",
            *(f'printf("%.17g\\n", ms{ci}[{k}]);' for k in range(n))]
    return decls, body


Q15_NEG = r"""
#include <math.h>
void rts1(const double *mf, const double *Pf, const int *gap, int n, double phi, double q, double *ms) {
    if(n<=0) return;
    ms[n-1]=mf[n-1];
    for(int k=n-2;k>=0;k--){
        double a=pow(phi,(double)gap[k+1]);
        double pp=a*a*Pf[k]+q*(1.0-a*a);
        double J=Pf[k]/pp;                  /* missing the a factor */
        ms[k]=mf[k]+J*(ms[k+1]-a*mf[k]);
    }
}
"""

def q02_cases() -> list[Case]:
    rng = np.random.default_rng(2)
    cases = []

    def add(t, x, f):
        n = len(t)
        if n < 3:
            p = 0.0
        else:
            a = b = d = gc = gs = rss = 0.0
            for ti, xi in zip(t, x):
                th = 2*math.pi*f*(ti - t[0])
                c, s = math.cos(th), math.sin(th)
                a += c*c; b += c*s; d += s*s
                gc += c*xi; gs += s*xi; rss += xi*xi
            det = a*d - b*b
            if rss <= 0 or not (det > 1e-12*a*d):
                p = 0.0
            else:
                p = (d*gc*gc - 2*b*gc*gs + a*gs*gs)/(det*rss)
                p = 0.0 if not math.isfinite(p) else min(1.0, max(0.0, p))
        cases.append(Case({"t": t, "x": x, "n": n, "f": f},
                          [(p, 1e-10, 1e-11)]))

    add([], [], 0.1)
    add([0], [2.0], 0.1)
    add([0, 1], [2.0, -1.0], 0.1)
    t = list(range(200)); f = 0.1
    x = [2*math.cos(2*math.pi*f*i) + 1.5*math.sin(2*math.pi*f*i) for i in t]
    add(t, x, f)
    add(list(range(137)), list(rng.normal(size=137)), 0.03)
    add(list(range(50)), [3.0]*50, 0.1)
    add(list(range(40)), [(-1.0)**i for i in range(40)], 0.5)
    add(list(range(40)), [(-1.0)**i for i in range(40)], 0.0)
    add(list(range(20)), [0.0]*20, 0.1)
    add([0, 1, 2], [1.0, 2.0, 4.0], 0.25)
    add(list(range(100)), [1e150*math.sin(0.2*i) for i in range(100)], 0.07)
    t = [0, 1, 3, 6, 10, 100, 1000, 1000000]
    add(t, [math.cos(0.3*ti) for ti in t], 0.1)
    return cases


def q02_emit(ci, case):
    d = case.args
    decls = carr(f"t{ci}", d["t"], "int") + carr(f"x{ci}", d["x"])
    body = [f"double p = bin_power(t{ci}, x{ci}, {d['n']}, {flit(d['f'])});",
            'printf("%.17g\\n", p);']
    return decls, body


Q02_NEG = r"""
#include <math.h>
double bin_power(const int *t, const double *x, int n, double f) {
    if (n < 3) return 0.0;
    double a=0,b=0,d=0,gc=0,gs=0,rss=0;
    for (int i=0;i<n;i++) {
        double th=6.283185307179586*f*(t[i]-t[0]);
        double c=cos(th), s=sin(th);
        a+=c*c; b+=c*s; d+=s*s; gc+=c*x[i]; gs+=s*x[i]; rss+=x[i]*x[i];
    }
    double det=a*d-b*b;
    double p=(d*gc*gc-2*b*gc*gs+a*gs*gs)/(det*rss);
    return p;
}
"""

# --------------------------------------------------------------------------
# Q03 quantile
# --------------------------------------------------------------------------
def q03_expected(x: list[float], p: float):
    vals = sorted(v for v in x if math.isfinite(v))
    m = len(vals)
    if m == 0:
        return NAN
    p = min(1.0, max(0.0, p))
    q = (m-1)*p
    lo = int(math.floor(q))
    if lo >= m-1:
        return vals[-1]
    return vals[lo] + (q-lo)*(vals[lo+1]-vals[lo])


def q03_cases() -> list[Case]:
    rng = np.random.default_rng(3)
    raw = [
        ([], 0.5),
        ([7.0], 0.0),
        ([7.0], 1.0),
        ([1.0, 2.0, 3.0, 4.0], 0.5),
        ([1.0, 2.0, 3.0, 4.0], 0.37),
        ([4.0, 2.0, 3.0, 1.0], 0.0),
        ([4.0, 2.0, 3.0, 1.0], 1.0),
        ([3.0, NAN, 1.0, INF, 2.0], 0.5),
        ([5.0, 5.0, 5.0, 5.0], 0.25),
        ([1e9 + 1e-3, 1e9 + 2e-3, 1e9 + 4e-3], 0.5),
        (list(rng.normal(size=101)), 0.9),
        ([NAN, -INF, INF], 0.5),
    ]
    cases = []
    for x, p in raw:
        exp = q03_expected(x, p)
        cases.append(Case({"x": x, "n": len(x), "p": p},
                          [(exp, 1e-15, 1e-18), (1.0, 0.0, 0.0)]))
    return cases


def q03_emit(ci, case):
    d = case.args
    n = d["n"]
    decls = carr(f"x{ci}", d["x"], const=False)
    body = [f"double work{ci}[{max(n,1)}];",
            f"double orig{ci}[{max(n,1)}];",
            f"memcpy(orig{ci}, x{ci}, sizeof(double)*{max(n,1)});",
            f"double q = quantile(x{ci}, {n}, {flit(d['p'])}, work{ci});",
            f"int same = (memcmp(orig{ci}, x{ci}, sizeof(double)*{max(n,1)}) == 0);",
            'printf("%.17g\\n", q);',
            'printf("%d\\n", same);']
    return decls, body


Q03_NEG = r"""
#include <math.h>
#include <stdlib.h>
static int c3(const void*a,const void*b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
double quantile(const double *x, int n, double p, double *work) {
    int m=0; for(int i=0;i<n;i++) if(isfinite(x[i])) work[m++]=x[i];
    if(!m) return NAN; qsort(work,m,sizeof(double),c3);
    int i=(int)(p*m); if(i>=m) i=m-1;
    return work[i];
}
"""

# --------------------------------------------------------------------------
# Q04 paired moments
# --------------------------------------------------------------------------
def q04_cases() -> list[Case]:
    rng = np.random.default_rng(4)
    cases = []

    def add(x, y):
        pairs = [(a, b) for a, b in zip(x, y) if math.isfinite(a) and math.isfinite(b)]
        m = len(pairs)
        if m == 0:
            out = [NAN]*5
        else:
            ox = pairs[0][0]
            oy = pairs[0][1]
            sx = [p[0]-ox for p in pairs]
            sy = [p[1]-oy for p in pairs]
            mx = math.fsum(sx)/m
            my = math.fsum(sy)/m
            if m < 2:
                out = [mx+ox, my+oy, NAN, NAN, NAN]
            else:
                vx = math.fsum((v-mx)**2 for v in sx)/(m-1)
                vy = math.fsum((v-my)**2 for v in sy)/(m-1)
                cx = math.fsum((sx[i]-mx)*(sy[i]-my) for i in range(m))/(m-1)
                out = [mx+ox, my+oy, vx, vy, cx]
        scale = max([abs(v) for v in x+y if math.isfinite(v)] + [1.0])
        vscale = max([abs(out[k]) for k in (2, 3, 4) if math.isfinite(out[k])] + [1e-300])
        cases.append(Case({"x": x, "y": y, "n": len(x)},
                          [(float(m), 0.0, 0.0),
                           (out[0], 1e-10, 1e-12*max(1.0, abs(out[0]))),
                           (out[1], 1e-10, 1e-12*max(1.0, abs(out[1]))),
                           (out[2], 1e-10, 1e-12*vscale),
                           (out[3], 1e-10, 1e-12*vscale),
                           (out[4], 1e-10, 1e-12*vscale)],
                          {"count": m}))

    add([], [])
    add([1.0], [2.0])
    add([1.0, NAN, 3.0], [2.0, 5.0, -INF])
    off = 1e9
    xx = [off + v for v in [1e-3, 2e-3, -4e-3, 0.0, 7e-3, 3e-3]]
    yy = [off + v for v in [2e-3, -1e-3, 5e-3, 4e-3, 0.0, -2e-3]]
    add(xx, yy)
    add([1e12+1e-3, 1e12-2e-3, 1e12+4e-3], [1e12+5e-3, 1e12+1e-3, 1e12-3e-3])
    add([1e150+1e140, 1e150+2e140, 1e150-1e140],
        [1e150-2e140, 1e150+1e140, 1e150+3e140])
    x = list(rng.normal(size=200)); y = [0.7*v + rng.normal(scale=0.1) for v in x]
    add(x, y)
    add([2.0]*50, [5.0]*50)
    return cases


def q04_emit(ci, case):
    d = case.args
    decls = carr(f"xx{ci}", d["x"], const=False) + carr(f"yy{ci}", d["y"], const=False)
    body = [f"double out{ci}[5];",
            f"int m = pair_moments(xx{ci}, yy{ci}, {d['n']}, out{ci});",
            'printf("%d\\n", m);',
            *(f'printf("%.17g\\n", out{ci}[{k}]);' for k in range(5))]
    return decls, body


Q04_NEG = r"""
#include <math.h>
int pair_moments(const double *x, const double *y, int n, double out[5]) {
    long long m=0; double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    for(int i=0;i<n;i++) if(isfinite(x[i])&&isfinite(y[i])) {
        m++; sx+=x[i]; sy+=y[i]; sxx+=x[i]*x[i]; syy+=y[i]*y[i]; sxy+=x[i]*y[i];
    }
    out[0]=sx/m; out[1]=sy/m;
    if(m<2){out[2]=out[3]=out[4]=NAN;}
    else {double d=m; out[2]=(sxx-sx*sx/d)/(d-1); out[3]=(syy-sy*sy/d)/(d-1); out[4]=(sxy-sx*sy/d)/(d-1);}
    return (int)m;
}
"""

# --------------------------------------------------------------------------
# Q05 Rayleigh
# --------------------------------------------------------------------------
def q05_expected(ang):
    finite = [a for a in ang if math.isfinite(a)]
    m = len(finite)
    if m == 0:
        return [NAN]*4
    C = math.fsum(math.cos(a) for a in finite)
    S = math.fsum(math.sin(a) for a in finite)
    R = math.hypot(C, S)
    R2 = R*R
    md = float(m)
    mean = math.atan2(S, C) if R > 0 else NAN
    if m == 1:
        p = 1.0
    else:
        m2 = md*md
        r2 = min(R2, m2)
        rad = max(0.0, 1.0 + 4*md + 4*(m2-r2))
        p = min(1.0, max(0.0, math.exp(-4*r2/(math.sqrt(rad)+1+2*md))))
    return [R/md, R2/md, p, mean]


def q05_cases() -> list[Case]:
    rng = np.random.default_rng(5)
    cases = []
    sets = [
        [],
        [1.0],
        [0.0, math.pi],
        list(rng.uniform(0, 2*math.pi, size=100)),
        [0.3 + rng.normal(scale=0.02) for _ in range(100)],
        [2*math.pi*((i*0.6180339887498949) % 1.0) for i in range(50000)],
        list(1e6 + rng.uniform(0, 2*math.pi, size=3700)),
        [NAN, 0.5, INF, -2.0],
    ]
    for ang in sets:
        out = q05_expected(ang)
        cases.append(Case({"ang": ang, "n": len(ang)},
                          [(out[0], 1e-12, 1e-13),
                           (out[1], 1e-12, 1e-12*max(1, abs(out[1]))),
                           (out[2], 1e-10, 1e-12),
                           (out[3], 1e-12, 1e-12)]))
    return cases


def q05_emit(ci, case):
    d = case.args
    decls = carr(f"a{ci}", d["ang"])
    body = [f"double out{ci}[4];",
            f"rayleigh(a{ci}, {d['n']}, out{ci});",
            *(f'printf("%.17g\\n", out{ci}[{k}]);' for k in range(4))]
    return decls, body


Q05_NEG = r"""
#include <math.h>
void rayleigh(const double *ang, int n, double out[4]) {
    double C=0,S=0; long long m=0;
    for(int i=0;i<n;i++) if(isfinite(ang[i])){C+=cos(ang[i]);S+=sin(ang[i]);m++;}
    if(!m){out[0]=out[1]=out[2]=out[3]=NAN;return;}
    double md=(double)m,R=hypot(C,S),R2=R*R;
    out[0]=R/md; out[1]=R2/md; out[2]=atan2(S,C);
    if(m==1){out[2]=1.0;return;}
    int nn=n*n;                    /* integer overflow for n > 46340 */
    double rad=1.0+4.0*md+4.0*((double)nn-R2);
    out[2]=exp(-4.0*R2/(sqrt(rad)+1.0+2.0*md));
}
"""


QUESTIONS: dict[str, Question] = {}


def register(q: Question):
    QUESTIONS[q.qid] = q


register(Question("q01",
    "double osc_predict(const double *P, double c, double s, double a, double q_osc, double q_ar, double r);",
    q01_cases(), q01_emit, Q01_NEG))
register(Question("q02",
    "double bin_power(const int *t, const double *x, int n, double f);",
    q02_cases(), q02_emit, Q02_NEG))
register(Question("q03",
    "double quantile(const double *x, int n, double p, double *work);",
    q03_cases(), q03_emit, Q03_NEG))
register(Question("q04",
    "int pair_moments(const double *x, const double *y, int n, double out[5]);",
    q04_cases(), q04_emit, Q04_NEG))
register(Question("q05",
    "void rayleigh(const double *ang, int n, double out[4]);",
    q05_cases(), q05_emit, Q05_NEG))
register(Question("q06",
    "void lag_cov(const int *t, const double *x, int n, int L, double *r, long long *cnt);",
    q06_cases(), q06_emit, Q06_NEG))
register(Question("q07",
    "double band_excess(const double *freq, const double *po, const double *pn, int m, int s, int e);",
    q07_cases(), q07_emit, Q07_NEG))
register(Question("q08",
    "double spectral_centroid(const double *freq, const double *po, const double *pn, int m, int s, int e, double *spread);",
    q08_cases(), q08_emit, Q08_NEG))
register(Question("q09",
    "double mineig3(const double *A);",
    q09_cases(), q09_emit, Q09_NEG))
register(Question("q10",
    "double bt_power(const int *t, const double *x, int n, int L, double f);",
    q10_cases(), q10_emit, Q10_NEG))
register(Question("q11",
    "void amp_phase(const double *t, const double *c, const double *s, int n, double T, double out[4]);",
    q11_cases(), q11_emit, Q11_NEG))
register(Question("q12",
    "void kalman_downdate(double m, double P, double y, double R, double *m0, double *P0);",
    q12_cases(), q12_emit, Q12_NEG))
register(Question("q13",
    "int sliding_cov(const double *x, const double *y, int n, int w, double *cov);",
    q13_cases(), q13_emit, Q13_NEG))
register(Question("q14",
    "double supplier_weight(const int *t, const double *s, const double *e, int n);",
    q14_cases(), q14_emit, Q14_NEG))
register(Question("q15",
    "void rts1(const double *mf, const double *Pf, const int *gap, int n, double phi, double q, double *ms);",
    q15_cases(), q15_emit, Q15_NEG))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--no-negative", action="store_true")
    a = ap.parse_args()
    ids = a.only or list(QUESTIONS)
    total_ok = True
    for qid in ids:
        q = QUESTIONS[qid]
        ok, errs, worst = run_question(q, a.keep)
        nf_ok, nf_detail = run_negative(q, a.keep)
        status = "PASS" if ok and (a.no_negative or nf_ok) else "FAIL"
        print(f"{qid}: {status}  cases={len(q.cases)}  worst_relerr={worst:.3g}")
        for e in errs[:12]:
            print("   ", e)
        if not a.no_negative:
            print(f"    negative: {'OK' if nf_ok else 'BAD'} - {nf_detail}")
        total_ok &= ok and (a.no_negative or nf_ok)
    print("ALL PASS" if total_ok else "FAILURES PRESENT")
    sys.exit(0 if total_ok else 1)
