<!-- profile=gpt-6-luna-low-ck qid=1 ts=2026-12-15T13:27:52+01:00 -->
<!-- answer -->
from datetime import date, timedelta

def ages(day, birth):
    current = date(1970, 1, 1) + timedelta(days=day)
    birthdays = (date(birth, 12, 1), date(birth, 1, 1), date(birth, 12, 31))
    return tuple(current.year - birth - ((current.month, current.day) < (b.month, b.day)) for b in birthdays)
