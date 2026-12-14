from datetime import date


def ages(day, birth):
    """Return ages for December 1, January 1 and December 31 birthdays.

    O(1) time and O(1) space. Pre-epoch days within years 1..9999 are supported
    via the proleptic Gregorian ordinal; birthdays themselves count as reached.
    """
    d = date.fromordinal(719163 + int(day))
    base = d.year - int(birth)
    md = (d.month, d.day)
    return (
        base - int(md < (12, 1)),
        base - int(md < (1, 1)),
        base - int(md < (12, 31)),
    )