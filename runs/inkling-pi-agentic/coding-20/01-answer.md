<!-- profile=inkling-pi qid=1 wall=250.4s completion_tokens=11363 rounds=4 execs=3 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:36:19 -->
<!-- tool transcript (not submitted) -->
```
$ cat > /tmp/ages_test.py << 'EOF'
from datetime import date, timedelta

def ages(day, birth):
    d = date(1970, 1, 1) + timedelta(days=day)
    y = d.year
    out = []
    for m, md in ((12, 1), (1, 1), (12, 31)):
        if y < birth:
            age = 0
        else:
            age = y - birth
            if (d.month, d.day) < (m, md):
                age -= 1
            if age < 0:
                age = 0
        out.append(int(age))
    return out[0], out[1], out[2]

# sanity tests
for day,birth in [(0,1970),(0,1969),(0,1971),(-1,1970),(1,1970),(-366,1969)]:
    print(day, birth, ages(day,birth), 'date', date(1970,1,1)+timedelta(days=day))
EOF
python3 /tmp/ages_test.py
0 1970 (0, 0, 0) date 1970-01-01
0 1969 (0, 1, 0) date 1970-01-01
0 1971 (0, 0, 0) date 1970-01-01
-1 1970 (0, 0, 0) date 1969-12-31
1 1970 (0, 0, 0) date 1970-01-02
-366 1969 (0, 0, 0) date 1968-12-31

$ python3 /tmp/ages_test.py && cat > /tmp/calcs.py << 'EOF'
from datetime import date, timedelta
base=date(1970,1,1)
for year in [1,2,1970,9999]:
    d=date(year,12,31)
    day=(d-base).days
    print('day',day,'date',d,'ages wrt birth',year,'->',__import__('builtins') is not None)
EOF
python3 /tmp/calcs.py
0 1970 (0, 0, 0) date 1970-01-01
0 1969 (0, 1, 0) date 1970-01-01
0 1971 (0, 0, 0) date 1970-01-01
-1 1970 (0, 0, 0) date 1969-12-31
1 1970 (0, 0, 0) date 1970-01-02
-366 1969 (0, 0, 0) date 1968-12-31
day -718798 date 0001-12-31 ages wrt birth 1 -> True
day -718433 date 0002-12-31 ages wrt birth 2 -> True
day 364 date 1970-12-31 ages wrt birth 1970 -> True
day 2932896 date 9999-12-31 ages wrt birth 9999 -> True

$ cat > /tmp/ages_test2.py << 'EOF'
from datetime import date, timedelta
base=date(1970,1,1)
def age(y,m,d,birth):
    d_date=date(y,m,d)
    print('date',d_date,'birth',birth,'ages',ages((d_date-base).days,birth))

def ages(day, birth):
    d = date(1970, 1, 1) + timedelta(days=day)
    y = d.year
    out=[]
    for m, md in ((12, 1), (1, 1), (12, 31)):
        if y < birth:
            age = 0
        else:
            age = y - birth
            if (d.month, d.day) < (m, md):
                age -= 1
            if age < 0:
                age = 0
        out.append(int(age))
    return tuple(out)

for y,m,d,b in [
    (1,1,1,1),(1,12,1,1),(1,12,31,1),
    (1,12,1,2), # date before birth year? birth later
    (1,1,1,2),
    (9999,1,1,1),(9999,12,31,1),
    (1900,12,1,1899),(1900,12,31,1899),(1900,1,1,1899),
    (1900,12,31,1900),(1900,1,1,1900),(1900,12,1,1900),
    (1,2,28,1) # Feb28 same year, Dec31 not occurred
    ]:
    age(y,m,d,b)
EOF
python3 /tmp/ages_test2.py
date 0001-01-01 birth 1 ages (0, 0, 0)
date 0001-12-01 birth 1 ages (0, 0, 0)
date 0001-12-31 birth 1 ages (0, 0, 0)
date 0001-12-01 birth 2 ages (0, 0, 0)
date 0001-01-01 birth 2 ages (0, 0, 0)
date 9999-01-01 birth 1 ages (9997, 9998, 9997)
date 9999-12-31 birth 1 ages (9998, 9998, 9998)
date 1900-12-01 birth 1899 ages (1, 1, 0)
date 1900-12-31 birth 1899 ages (1, 1, 1)
date 1900-01-01 birth 1899 ages (0, 1, 0)
date 1900-12-31 birth 1900 ages (0, 0, 0)
date 1900-01-01 birth 1900 ages (0, 0, 0)
date 1900-12-01 birth 1900 ages (0, 0, 0)
date 0001-02-28 birth 1 ages (0, 0, 0)

```
<!-- answer -->
from datetime import date, timedelta

def ages(day, birth):
    """Return integer ages on the date `day` relative to 1970-01-01.

    Assumes birthdays on December 1, January 1 and December 31, in that order,
    and counts a birthday once it occurs. The date is computed exactly with proleptic
    Gregorian calendar arithmetic; runtime is O(1), for pre-epoch dates in years 1..9999.
    """
    d = date(1970, 1, 1) + timedelta(days=day)
    y = d.year
    out = []
    for m, md in ((12, 1), (1, 1), (12, 31)):
        if y < birth:
            out.append(0)
            continue
        age = y - birth
        if (d.month, d.day) < (m, md):
            age -= 1
        if age < 0:
            age = 0
        out.append(int(age))
    return (out[0], out[1], out[2])