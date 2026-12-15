from datetime import date, timedelta

def ages(day, birth):
    current = date(1970, 1, 1) + timedelta(days=day)
    result = []
    for month, day_of_month in ((12, 1), (1, 1), (12, 31)):
        age = current.year - birth - ((current.month, current.day) < (month, day_of_month))
        result.append(max(0, age))
    return result
