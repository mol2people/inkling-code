<!-- profile=llama33-70b-ck qid=1 ts=2026-12-16T00:28:41+0100 -->
<!-- answer -->
import datetime


_EPOCH_ORDINAL = datetime.date(1970, 1, 1).toordinal()


def ages(day, birth):
    d = datetime.date.fromordinal(_EPOCH_ORDINAL + int(day))
    year = d.year
    md = (d.month, d.day)
    return (
        int(year - birth - (md < (12, 1))),
        int(year - birth - (md < (1, 1))),
        int(year - birth - (md < (12, 31))),
    )
