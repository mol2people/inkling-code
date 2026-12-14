<!-- profile=inkling-pi qid=1 wall=173.5s completion_tokens=7390 rounds=5 execs=4 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:35:15 -->
<!-- tool transcript (not submitted) -->
```
>>> from datetime import date, timedelta
import datetime as dt

def ages(day, birth):
    d = date(1970,1,1) + timedelta(days=day)
    birthdays = [
        (12,1),
        (1,1),
        (12,31),
    ]
    res = []
    for mo, day_ in birthdays:
        age = d.year - birth
        if (d.month, d.day) < (mo, day_):
            age -= 1
        res.append(age)
    return res

for d in [-719162, -1, 0, 1, 10957, 10958]:
    print(d, ages(d, 2000))

-719162 [-2000, -1999, -2000]
-1 [-31, -31, -31]
0 [-31, -30, -31]
1 [-31, -30, -31]
10957 [-1, 0, -1]
10958 [-1, 0, -1]

>>> for day, label in [(-719162,'0001-01-01'), (-717? if False else day, 'x')]: pass

# test dates at min/max
from datetime import date, timedelta
for d in [date(1,1,1), date(1,12,1), date(1,12,31), date(9999,12,31), date(9999,12,1), date(9999,1,1)]:
    day = (d - date(1970,1,1)).days
    print(d, ages(day, 1), ages(day, 9999), ages(day, 1970))

Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 31, in run
    tree = ast.parse(code)
           ^^^^^^^^^^^^^^^
  File "/Users/bulat/Documents/inkling-code/.micromamba/env/lib/python3.12/ast.py", line 52, in parse
    return compile(source, filename, mode, flags,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<unknown>", line 1
    for day, label in [(-719162,'0001-01-01'), (-717? if False else day, 'x')]: pass
                                                    ^
SyntaxError: invalid syntax

[error raised]
>>> for d in [date(1,1,1), date(1,12,1), date(1,12,31), date(9999,12,31), date(9999,12,1), date(9999,1,1), date(1970,1,1)]:
    day = (d - date(1970,1,1)).days
    print(d, ages(day, 1), ages(day, 9999), ages(day, 1970))

0001-01-01 [-1, 0, -1] [-9999, -9998, -9999] [-1970, -1969, -1970]
0001-12-01 [0, 0, -1] [-9998, -9998, -9999] [-1969, -1969, -1970]
0001-12-31 [0, 0, 0] [-9998, -9998, -9998] [-1969, -1969, -1969]
9999-12-31 [9998, 9998, 9998] [0, 0, 0] [8029, 8029, 8029]
9999-12-01 [9998, 9998, 9997] [0, 0, -1] [8029, 8029, 8028]
9999-01-01 [9997, 9998, 9997] [-1, 0, -1] [8028, 8029, 8028]
1970-01-01 [1968, 1969, 1968] [-8030, -8029, -8030] [-1, 0, -1]

>>> for d in [date(1969,12,31), date(1970,12,31), date(1972,12,31), date(1972,2,28), date(1972,2,29)]:
    day = (d - date(1970,1,1)).days
    print(d, ages(day, 1900), ages(day, 2000))

1969-12-31 [69, 69, 69] [-31, -31, -31]
1970-12-31 [70, 70, 70] [-30, -30, -30]
1972-12-31 [72, 72, 72] [-28, -28, -28]
1972-02-28 [71, 72, 71] [-29, -28, -29]
1972-02-29 [71, 72, 71] [-29, -28, -29]

```
<!-- answer -->
from datetime import date, timedelta

def ages(day, birth):
    """Return integer ages at this date for December 1, January 1 and December 31 birthdays.

    Uses Gregorian calendar via datetime and is O(1) time/space. Birthday itself is included.
    """
    d = date(1970, 1, 1) + timedelta(days=day)
    out = []
    for month, day_in_month in ((12, 1), (1, 1), (12, 31)):
        age = d.year - birth
        if (d.month, d.day) < (month, day_in_month):
            age -= 1
        out.append(age)
    return out
