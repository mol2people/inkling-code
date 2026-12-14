from datetime import date

def ages(day, birth):
    d = date.fromordinal(date(1970, 1, 1).toordinal() + int(day))
    y, md = d.year, (d.month, d.day)
    return tuple(int(y - birth - (md < b)) for b in ((12, 1), (1, 1), (12, 31)))