"""month_messages(messages, month, today): message numbers for the month so far.

Covers day 1 of `month` up to and including `today`, using India dates.
"""
import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

IST = timezone(timedelta(hours=5, minutes=30))
SILENT_DAYS = 14


def _to_date(value):
    if "T" not in value and " " not in value:
        return date.fromisoformat(value)
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST).date()


def _half_up(number, places):
    return Decimal(number).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def month_messages(messages, month, today):
    year, mon = (int(x) for x in month.split("-"))
    first = date(year, mon, 1)
    end = min(_to_date(today), date(year, mon, calendar.monthrange(year, mon)[1]))

    prev_year, prev_mon = (year, mon - 1) if mon > 1 else (year - 1, 12)
    prev_first = date(prev_year, prev_mon, 1)
    prev_end = date(prev_year, prev_mon,
                    min(end.day, calendar.monthrange(prev_year, prev_mon)[1]))

    days_by_patient = defaultdict(list)
    for m in messages:
        days_by_patient[m["patient"]].append(_to_date(m["at"]))

    total = kept_talking = brought_back = last_month = 0
    for days in days_by_patient.values():
        days.sort()
        this_month = [d for d in days if first <= d <= end]
        total += len(this_month)
        if len(this_month) >= 2:
            kept_talking += 1
        last_month += sum(1 for d in days if prev_first <= d <= prev_end)
        # Brought back: a message this month at least 14 days after the
        # patient's previous one. A first-ever message never counts. Once each.
        for prev, cur in zip(days, days[1:]):
            if first <= cur <= end and (cur - prev).days >= SILENT_DAYS:
                brought_back += 1
                break

    change_pct = None
    if last_month:
        change_pct = int(_half_up(Decimal((total - last_month) * 100) / last_month, 0))

    return {
        "messages": total,
        "kept_talking": kept_talking,
        "hours": float(_half_up(Decimal(total) / 60, 1)),
        "brought_back": brought_back,
        "same_days_last_month": last_month,
        "change_pct": change_pct,
    }
