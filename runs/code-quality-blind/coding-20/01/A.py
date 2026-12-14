import datetime as dt

_EPOCH_ORD = dt.date(1970, 1, 1).toordinal()  # 719163

def ages(day, birth):
    """Ages on integer day (offset from 1970-01-01) for birthdays on
    Dec 1, Jan 1, Dec 31 of the given birth year, in that order.
    Proleptic Gregorian calendar, years 1..9999; O(1), exact integers."""
    d = dt.date.fromordinal(_EPOCH_ORD + int(day))
    md = (d.month, d.day)
    out = []
    for bmd in ((12, 1), (1, 1), (12, 31)):
        out.append(d.year - birth - (1 if md < bmd else 0))
    return tuple(out)