<!-- profile=opus55-medium qid=1 wall=15 completion_tokens=900 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:43:06Z -->

<!-- tool transcript (not submitted) -->
Map day to proleptic Gregorian date via date.fromordinal(epoch_ordinal+day); age = year-birth minus 1 if (month,day) precedes birthday (inclusive of birthday). Tested epoch, birthday boundaries (Nov30/Dec1/Dec30/Dec31), year 1 and 9999, pre-epoch leap day. All as expected.

<!-- answer -->
from datetime import date

def ages(day, birth):
    d = date.fromordinal(date(1970, 1, 1).toordinal() + int(day))
    y, md = d.year, (d.month, d.day)
    return tuple(int(y - birth - (md < b)) for b in ((12, 1), (1, 1), (12, 31)))
