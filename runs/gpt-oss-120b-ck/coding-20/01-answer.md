<!-- profile=gpt-oss-120b-ck qid=1 ts=2026-12-16T15:00:00 -->
<!-- answer -->
import datetime
import numpy as np

def ages(day: int, birth: int):
    """Return ages (Dec 1, Jan 1, Dec 31) on the given day.
    day is days since 1970‑01‑01 (can be negative). birth is the birth year.
    """
    base = datetime.date(1970, 1, 1)
    target = base + datetime.timedelta(days=int(day))
    def age_on(month, day_of_month):
        try:
            bday = target.replace(month=month, day=day_of_month)
        except ValueError:
            # invalid date (e.g., Feb 30) never occurs for given months
            raise
        if bday <= target:
            return target.year - birth
        return target.year - birth - 1
    dec1 = age_on(12, 1)
    jan1 = age_on(1, 1)
    dec31 = age_on(12, 31)
    return (dec1, jan1, dec31)
