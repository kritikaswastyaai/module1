"""after_hours(time, hours): was a message sent outside opening hours?

Times are India time (+05:30). Any other offset (e.g. "Z") is converted first.
Closing time itself counts as after hours; a day missing from `hours` is
closed all day.
"""
from datetime import datetime, time as dtime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
_DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def _parse(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST)


def after_hours(time, hours):
    local = _parse(time)
    by_day = {str(k).lower(): v for k, v in hours.items()}
    window = by_day.get(_DAYS[local.weekday()])
    if not window:
        return {"after_hours": True}
    opens, closes = (dtime.fromisoformat(x) for x in window)
    return {"after_hours": not (opens <= local.time() < closes)}
