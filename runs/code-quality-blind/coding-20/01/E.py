from datetime import date

def ages(day, birth):
    d = date.fromordinal(int(day) + 719163)  # 1970-01-01 has ordinal 719163
    y, md = d.year, (d.month, d.day)
    base = y - int(birth)
    return (base - (md < (12, 1)), base, base - (md < (12, 31)))