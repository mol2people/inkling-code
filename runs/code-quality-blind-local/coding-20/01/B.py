from datetime import date, timedelta

def ages(day, birth):
    d = date(1970, 1, 1) + timedelta(days=day)
    y = d.year
    md = (d.month, d.day)
    return (
        y - birth if md >= (12, 1) else y - birth - 1,
        y - birth,
        y - birth if md >= (12, 31) else y - birth - 1,
    )
