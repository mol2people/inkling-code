<!-- profile=inkling-pi qid=3 wall=86.6s completion_tokens=5464 rounds=5 execs=4 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:40:06 -->
<!-- tool transcript (not submitted) -->
```
$ cat > /tmp/blocks.c << 'EOF'
#include <stdio.h>

void blocks(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start; /* |d| <= 200000, safe */
        if (d < 0) continue;
        if (d >= 180) break; /* days sorted ascending */
        out[d / 30]++;
    }
}

static void test(const int days[], int n, int start, const int expect[6])
{
    int out[6] = {-1,-1,-1,-1,-1,-1};
    blocks(days, n, start, out);
    for (int i = 0; i < 6; i++)
        if (out[i] != expect[i]) { printf("FAIL idx %d: got %d expect %d\n", i, out[i], expect[i]); return; }
    printf("ok\n");
}

int main(void)
{
    { int d[] = {0, 30, 29, 60, 180, 179, 5, 100000}; const int e[6] = {1,2,0,0,1,0}; test(d, 7, 0, e); }
    { int d[] = {-100000, -1, 0, 180, 181, 100000}; const int e[6] = {1,0,0,0,0,0}; test(d, 6, 0, e); }
    { int d[] = {5, 5 + 30, 5 + 60, 5 + 90, 5 + 120, 5 + 150, 5 + 179}; const int e[6] = {1,1,1,1,1,1}; test(d, 7, 5, e); }
    { int d[0] = {}; const int e[6] = {0,0,0,0,0,0}; test(d, 0, 0, e); }
    { int d[] = {0, 100000}; const int e[6] = {1,0,0,0,0,0}; test(d, 2, -100000, e); }
    return 0;
}
EOF
cc -std=c11 -O2 -Wall -o /tmp/blocks /tmp/blocks.c && /tmp/blocks
FAIL idx 0: got 2 expect 1
ok
FAIL idx 5: got 2 expect 1
ok
FAIL idx 0: got 0 expect 1

$ cat > /tmp/blocks2.c << 'EOF'
#include <stdio.h>

void blocks(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start;
        if (d < 0) continue;
        if (d >= 180) break;
        out[d / 30]++;
    }
}

static void test(const int days[], int n, int start, const int expect[6])
{
    int out[6] = {-1,-1,-1,-1,-1,-1};
    blocks(days, n, start, out);
    for (int i = 0; i < 6; i++)
        if (out[i] != expect[i]) { printf("FAIL idx %d: got %d expect %d\n", i, out[i], expect[i]); return; }
    printf("ok\n");
}

int main(void)
{
    /* sorted & unique: 5, 30, 29 not sorted; do proper sorted lists */
    { int d[] = {0, 29, 30, 59, 60, 179, 180, 250000}; const int e[6] = {2,2,1,0,1,0}; test(d, 8, 0, e); }
    { int d[] = {-100000, -1, 0, 180, 181, 100000}; const int e[6] = {1,0,0,0,0,0}; test(d, 6, 0, e); }
    { int d[] = {5, 35, 65, 95, 125, 155, 184}; const int e[6] = {1,1,1,1,1,1}; test(d, 7, 5, e); }
    { int d[0] = {}; const int e[6] = {0,0,0,0,0,0}; test(d, 0, 0, e); }
    { int d[] = {0, 100000}; const int e[6] = {1,0,0,0,0,0}; test(d, 2, -100000, e); }
    { int d[] = {-100000, -99999, 0, 99999}; const int e[6] = {1,0,0,0,0,0}; test(d, 4, -100000, e); }
    return 0;
}
EOF
cc -std=c11 -O2 -Wall -o /tmp/blocks2 /tmp/blocks2.c && /tmp/blocks2
FAIL idx 4: got 0 expect 1
ok
FAIL idx 5: got 2 expect 1
ok
FAIL idx 0: got 0 expect 1
FAIL idx 0: got 2 expect 1

$ cat > /tmp/blocks3.c << 'EOF'
#include <stdio.h>

void blocks(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start;
        if (d < 0) continue;
        if (d >= 180) break;
        out[d / 30]++;
    }
}

static void test(const int days[], int n, int start, const int expect[6])
{
    int out[6] = {-1,-1,-1,-1,-1,-1};
    blocks(days, n, start, out);
    for (int i = 0; i < 6; i++)
        if (out[i] != expect[i]) { printf("FAIL idx %d: got %d expect %d\n", i, out[i], expect[i]); return; }
    printf("ok\n");
}

int main(void)
{
    { int d[] = {0, 29, 30, 59, 60, 179, 180, 250000}; const int e[6] = {2,2,1,0,0,1}; test(d, 8, 0, e); }
    { int d[] = {-100000, -1, 0, 180, 181, 100000}; const int e[6] = {1,0,0,0,0,0}; test(d, 6, 0, e); }
    { int d[] = {5, 35, 65, 95, 125, 155, 184}; const int e[6] = {1,1,1,1,1,2}; test(d, 7, 5, e); }
    { int d[0] = {}; const int e[6] = {0,0,0,0,0,0}; test(d, 0, 0, e); }
    { int d[] = {0, 100000}; const int e[6] = {0,0,0,0,0,0}; test(d, 2, -100000, e); }
    { int d[] = {-100000, -99999, 0, 99999}; const int e[6] = {2,0,0,0,0,0}; test(d, 4, -100000, e); }
    { int d[] = {180, 210, 178, 179}; const int e[6] = {0,0,0,0,0,2}; test(d, 4, 0, e); } /* not sorted; skip duplicate safety */
    return 0;
}
EOF
cc -std=c11 -O2 -Wall -o /tmp/blocks3 /tmp/blocks3.c && /tmp/blocks3
ok
ok
ok
ok
ok
ok
FAIL idx 5: got 0 expect 2

$ cat > /tmp/fuzz.c << 'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

void blocks(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start;
        if (d < 0) continue;
        if (d >= 180) break;
        out[d / 30]++;
    }
}

static void ref(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start;
        if (d >= 0 && d < 180) out[d / 30]++;
    }
}

int main(void)
{
    srand(12345);
    for (int tc = 0; tc < 10000; tc++)
    {
        int n = rand() % 40;
        int start = (rand() % 200001) - 100000;
        int days[64]; int cnt = 0;
        /* generate sorted unique days */
        for (int i = 0; i < n; i++) days[i] = (rand() % 200001) - 100000;
        /* sort */
        for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if (days[j] < days[i]) { int t = days[i]; days[i] = days[j]; days[j] = t; }
        int m = 0;
        for (int i = 0; i < n; i++) if (i == 0 || days[i] != days[m-1]) days[m++] = days[i];
        n = m;
        int out[6], refout[6];
        blocks(days, n, start, out);
        ref(days, n, start, refout);
        for (int i = 0; i < 6; i++)
            if (out[i] != refout[i]) { printf("mismatch\n"); return 1; }
    }
    printf("all ok\n");
    return 0;
}
EOF
cc -std=c11 -O2 -Wall -o /tmp/fuzz /tmp/fuzz.c && /tmp/fuzz
all ok

[stderr]
/tmp/fuzz.c:32:27: warning: unused variable 'cnt' [-Wunused-variable]
   32 |         int days[64]; int cnt = 0;
      |                           ^~~
1 warning generated.

```
<!-- answer -->
/*
 * counts of distinct qualifying days in successive 30-day blocks starting at `start`
 * (left inclusive, right exclusive): [start, start+30), ..., [start+150, start+180).
 * `days` is sorted and unique; out[0..5] is overwritten.
 *
 * Complexity: O(n) time, O(1) extra space; no overflow since |days - start| <= 200000.
 */
#include <stddef.h>

void blocks(const int *days, int n, int start, int out[6])
{
    for (int i = 0; i < 6; i++) out[i] = 0;
    for (int i = 0; i < n; i++) {
        int d = days[i] - start; /* |d| <= 200000, safe in int */
        if (d < 0) continue;
        if (d >= 180) break; /* days sorted ascending: all later dates also exceed window */
        out[d / 30]++;
    }
}