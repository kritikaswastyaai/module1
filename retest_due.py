"""retest_due(reports, intervals, today): when is each patient due a retest?

Test names are sorted into a group (case-insensitive, first match wins, so
HbA1c is checked before CBC). Names that match nothing are ignored.
Due date = report date + interval - 15 days.
"""
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
LEAD_DAYS = 15
WEEKS_AHEAD = 4

# Order matters: "Glycosylated Haemoglobin" must hit hba1c before cbc.
GROUPS = [
    ("hba1c", ("hba1c", "glycosylated", "a1c")),
    ("lipid", ("ldl", "hdl", "cholesterol", "triglyceride")),
    ("tsh", ("tsh",)),
    ("vitamin_d", ("vitamin d", "25 oh")),
    ("b12", ("b12", "cobalamin")),
    ("cbc", ("haemoglobin", "hemoglobin", "hb%")),
]


def _to_date(value):
    if "T" not in value and " " not in value:
        return date.fromisoformat(value)
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=IST)
    return dt.astimezone(IST).date()


def classify(test_name):
    # Hyphens become spaces so "Vitamin D (25-OH)" matches "25 oh".
    text = " ".join(test_name.lower().replace("-", " ").split())
    for group, keywords in GROUPS:
        if any(k in text for k in keywords):
            return group
    return None


def retest_due(reports, intervals, today):
    today_d = _to_date(today)

    due = {}  # patient -> {group: due date}; the latest report wins
    for r in reports:
        report_day = _to_date(r["report_at"])
        for name in r["tests"]:
            group = classify(name)
            if group is None or group not in intervals:
                continue
            due_day = report_day + timedelta(days=intervals[group] - LEAD_DAYS)
            groups = due.setdefault(r["patient"], {})
            if group not in groups or due_day > groups[group]:
                groups[group] = due_day

    months = {}
    weeks = [set() for _ in range(WEEKS_AHEAD)]
    for patient, groups in due.items():
        for due_day in groups.values():
            months.setdefault(due_day.strftime("%Y-%m"), set()).add(patient)
            offset = (due_day - today_d).days
            if 0 <= offset < 7 * WEEKS_AHEAD:
                weeks[offset // 7].add(patient)

    return {
        "due_dates": {p: {g: d.isoformat() for g, d in groups.items()}
                      for p, groups in due.items()},
        "patients_due_by_month": {m: len(months[m]) for m in sorted(months)},
        "next_4_weeks": [len(w) for w in weeks],
    }
