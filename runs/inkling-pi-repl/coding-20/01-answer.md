<!-- profile=inkling-pi qid=1 wall=154.7s completion_tokens=6956 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:07:20 -->
<!-- tool transcript (not submitted) -->
```
>>> from datetime import date
print(date(1970,1,1).toordinal())
print(date(9999,12,31).toordinal())
print(date(1,1,1).toordinal())
print(date.fromordinal(date(1970,1,1).toordinal() + (date(1,1,1).toordinal() - date(1970,1,1).toordinal())))

719163
3652059
1
0001-01-01

>>> def ages(day, birth):
    import datetime
    cur = datetime.date.fromordinal(datetime.date(1970,1,1).toordinal() + day)
    y = cur.year
    out=[]
    for m,d in [(12,1),(1,1),(12,31)]:
        b = datetime.date(y,m,d)
        age = y - birth
        if cur < b:
            age -= 1
        if age < 0:
            age = 0
        out.append(age)
    return out

for d in [date(1,1,1), date(1970,1,1), date(1971,1,1), date(1970,12,1), date(1970,12,31), date(1,12,1), date(9999,12,31)]:
    day = d.toordinal()-date(1970,1,1).toordinal()
    print(d, ages(day, 1970 if d.year>=1970 else d.year))

0001-01-01 [0, 0, 0]
1970-01-01 [0, 0, 0]
1971-01-01 [0, 1, 0]
1970-12-01 [0, 0, 0]
1970-12-31 [0, 0, 0]
0001-12-01 [0, 0, 0]
9999-12-31 [8029, 8029, 8029]

```
<!-- answer -->
from datetime import date

_EPOCH = date(1970, 1, 1)
_EPOCH_ORDINAL = _EPOCH.toordinal()


def ages(day, birth):
    """Return the ages at the window start (the date for `day` in proleptic Gregorian calendar),
    assuming birthdays on December 1, January 1 and December 31 respectively.
    A birthday date is included. `day` is days relative to 1970-01-01 and requires years 1..9999.
    Runs in O(1) time using integer calendar arithmetic with no floating point.
    """
    cur = date.fromordinal(_EPOCH_ORDINAL + day)
    year = cur.year
    result = []

    for month, month_day in ((12, 1), (1, 1), (12, 31)):
        birthday = date(year, month, month_day)
        age = year - birth
        if cur < birthday:
            age -= 1
        if age < 0:
            age = 0
        result.append(age)

    return tuple(result)