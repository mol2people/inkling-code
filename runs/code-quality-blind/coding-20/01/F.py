from datetime import date, timedelta

_EPOCH = date(1970, 1, 1)

def ages(day, birth):
    """Age on day for birthdays Dec 1, Jan 1, Dec 31 (birthday included)."""
    d = _EPOCH + timedelta(days=int(day))
    def age(bm, bd):
        if (d.year, d.month, d.day) >= (birth, bm, bd):
            return d.year - birth
        return d.year - birth - 1
    return (age(12, 1), age(1, 1), age(12, 31))