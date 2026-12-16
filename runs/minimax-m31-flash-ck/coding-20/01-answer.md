<!-- profile=minimax-m31-flash-ck qid=1 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def _civil_from_days(z):
    """Proleptic Gregorian (year, month, day) for a day count relative to 1970-01-01.

    Pure integer arithmetic (Howard Hinnant's civil_from_days), so it works for
    any day number, including pre-epoch dates in years 1..9999.
    """
    z = int(z) + 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y += (m <= 2)
    return int(y), int(m), int(d)


def ages(day, birth):
    """Ages of a person born in year ``birth`` under three assumed birthdays.

    Returns (age_dec1, age_jan1, age_dec31): the number of full years elapsed
    on the given day when the birthday falls on December 1, January 1 and
    December 31 of the birth year, respectively.  The birthday itself counts,
    so the age increments on that calendar day.

    O(1) time and O(1) memory; the only arithmetic is exact integer work.
    """
    y, m, d = _civil_from_days(day)
    b = int(birth)
    out = []
    for bm, bd in ((12, 1), (1, 1), (12, 31)):
        age = y - b
        if (m, d) < (bm, bd):
            age -= 1
        out.append(int(age))
    return tuple(out)
