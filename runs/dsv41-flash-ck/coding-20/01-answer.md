<!-- profile=dsv41-flash-ck qid=1 wall=135 completion_tokens=140 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:23:38Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Used datetime.date.fromordinal(719163 + day) to support pre-epoch and years 1..9999.
Age = year - birth, decremented when (month, day) is strictly before the birthday month/day;
Jan 1 never decrements. Tested epoch, 2000 dates, year 1 and year 9999 edge cases.
```

<!-- answer -->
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
