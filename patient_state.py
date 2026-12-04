"""patient_state(first_report, messages, today): one state per patient.

Checked in this order:
  1. first report more than 84 days ago  -> "Not in a journey"
  2. first report this month             -> "New"
  3. a message this month 14+ days after the previous one -> "Brought back"
  4. last message 0-6 days ago           -> "Still talking"
  5. last message 7-13 days ago          -> "Going quiet"
  6. older, or no messages               -> "Silent"
"""
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
JOURNEY_DAYS = 84
SILENT_GAP_DAYS = 14


def _to_date(value):
    if "T" not in value and " " not in value:
        return date.fromisoformat(value)
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST).date()


def patient_state(first_report, messages, today):
    first = _to_date(first_report)
    now = _to_date(today)
    days = sorted(d for d in map(_to_date, messages) if d <= now)

    if (now - first).days > JOURNEY_DAYS:
        return "Not in a journey"

    if (first.year, first.month) == (now.year, now.month):
        return "New"

    for prev, cur in zip(days, days[1:]):
        if (cur.year, cur.month) == (now.year, now.month) \
                and (cur - prev).days >= SILENT_GAP_DAYS:
            return "Brought back"

    if not days:
        return "Silent"
    age = (now - days[-1]).days
    if age <= 6:
        return "Still talking"
    if age <= 13:
        return "Going quiet"
    return "Silent"
