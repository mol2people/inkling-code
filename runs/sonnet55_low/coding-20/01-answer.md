<!-- profile=sonnet55_low qid=1 wall=12 completion_tokens=400 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:35:52Z -->

<!-- tool transcript (not submitted) -->
Used datetime.date.fromordinal (proleptic Gregorian, offset 719163). Age = year diff minus 1 if the (month,day) precedes the birthday; Jan 1 always year diff. Tested boundaries 0001-01-01, 9999-12-31, birthday-eve/day for Dec 1/Dec 31, epoch. All correct.

<!-- answer -->
from datetime import date

def ages(day, birth):
    d = date.fromordinal(int(day) + 719163)  # 1970-01-01 has ordinal 719163
    y, md = d.year, (d.month, d.day)
    base = y - int(birth)
    return (base - (md < (12, 1)), base, base - (md < (12, 31)))
