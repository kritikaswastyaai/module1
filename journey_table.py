"""journey_table(patients, today): weekly engagement by month of first report.

Week W starts at the first report time + 7 * (W - 1) days and lasts 7 days
(start inclusive, end exclusive). A patient has "reached" week W once its
start is not after `today`. Each cell is the whole-number percent of reached
patients who sent a message in that week; weeks nobody has reached are None.
`running` lists the weeks that someone has reached but not yet finished.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

IST = timezone(timedelta(hours=5, minutes=30))
WEEKS = 12
WEEK = timedelta(days=7)


def _parse(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST)


def _percent(part, whole):
    return int((Decimal(part * 100) / whole).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def journey_table(patients, today):
    now = _parse(today)

    by_month = {}
    for p in patients:
        first = _parse(p["first_report"])
        messages = [m for m in map(_parse, p["messages"]) if m <= now]
        by_month.setdefault(first.strftime("%Y-%m"), []).append((first, messages))

    rows = []
    for month in sorted(by_month):
        members = by_month[month]
        weeks, running = [], []
        for w in range(WEEKS):
            reached = messaged = 0
            unfinished = False
            for first, messages in members:
                start = first + WEEK * w
                end = start + WEEK
                if start > now:
                    continue
                reached += 1
                if any(start <= m < end for m in messages):
                    messaged += 1
                if end > now:
                    unfinished = True
            weeks.append(_percent(messaged, reached) if reached else None)
            if unfinished:
                running.append(w + 1)
        rows.append({"month": month, "started": len(members),
                     "weeks": weeks, "running": running})
    return {"rows": rows}
