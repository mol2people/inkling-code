import numpy as np


def ages(day, birth):
    """Return (age@Dec 1, age@Jan 1, age@Dec 31) on the given day.

    `day` is the number of days relative to 1970-01-01 (day 0 is the epoch),
    and `birth` is the birth year. The date is converted with NumPy's
    datetime64 (proleptic Gregorian), so years 1..9999 and pre-epoch days
    are supported exactly. The age for each hypothetical birthday is the
    completed year difference, incremented on the birthday itself; exact
    integer arithmetic is used, so no floating-point rounding is involved.
    """
    day = int(day)
    birth = int(birth)
    dt = np.datetime64('1970-01-01', 'D') + np.timedelta64(day, 'D')
    y, m, d = map(int, str(dt).split('-'))
    out = []
    for bm, bd in ((12, 1), (1, 1), (12, 31)):
        age = y - birth
        if (m, d) < (bm, bd):
            age -= 1
        out.append(age)
    return tuple(out)
