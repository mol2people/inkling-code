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
