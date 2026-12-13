from datetime import date
def ages(day,birth):
    d=date(1970,1,1).fromordinal(date(1970,1,1).toordinal()+day)
    return tuple(d.year-birth-((d.month,d.day)<m) for m in ((12,1),(1,1),(12,31)))
