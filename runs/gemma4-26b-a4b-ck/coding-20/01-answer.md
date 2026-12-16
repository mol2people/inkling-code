<!-- profile=gemma4-26b-a4b-ck qid=1 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import datetime

def ages(day, birth_year):
    """
    Calculates ages on a given day relative to 1970-01-01 for three specific birthdays.
    
    Args:
        day: Integer day relative to 1970-01-01.
        birth_year: Integer year of birth.
        
    Returns:
        A tuple of three integer ages for birthdays on Dec 1, Jan 1, and Dec 31.
    """
    epoch = datetime.date(1970, 1, 1)
    current_date = epoch + datetime.timedelta(days=day)
    
    res = []
    # Birthdays: December 1, January 1, and December 31
    for m, d in [(12, 1), (1, 1), (12, 31)]:
        age = current_date.year - birth_year
        if (current_date.month, current_date.day) < (m, d):
            age -= 1
        res.append(age)
    return tuple(res)
