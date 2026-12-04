# Module 1: the 8 calculators

Eight small calculators for a patient-messaging service. Plain Python, standard library only (tested on Python 3.14). Each calculator is one file with a matching `test_*.py` file. Times are India time (+05:30); times in other zones, such as `...Z`, are converted first.

| File | Function | What it does |
|---|---|---|
| `after_hours.py` | `after_hours(time, hours)` | Was a message sent outside opening hours? Closing time counts as after hours; a day missing from `hours` is closed all day. |
| `month_messages.py` | `month_messages(messages, month, today)` | Message numbers from day 1 of the month to today, with the change against the same days last month. |
| `patient_state.py` | `patient_state(first_report, messages, today)` | One state per patient: Not in a journey, New, Brought back, Still talking, Going quiet or Silent. |
| `journey_table.py` | `journey_table(patients, today)` | Weekly "who messaged" percentages, grouped by the month of the first report. |
| `retest_due.py` | `retest_due(reports, intervals, today)` | Retest due dates per patient, patients due per month, and patients due in the next 4 weeks. |
| `pick_condition.py` | `pick_condition(values, sex)` | Picks the first matching condition from lab values, and lists all matches. |
| `before_after.py` | `before_after(pairs, direction, amount)` | Median before and after for a test, and how many patients improved (hidden below 10 pairs). |
| `delivery_summary.py` | `delivery_summary(report_ids, rows)` | Delivered, failed and no-tick counts for sent reports, with failures grouped by Meta error code. |

## Run the tests

From this folder:

```powershell
python -m unittest discover -v
```

Run one calculator's tests with, for example, `python -m unittest test_patient_state -v`.

## Try a calculator by hand

```powershell
python
```

```python
from patient_state import patient_state
patient_state("2026-11-12", [], "2026-11-30")   # 'New'
```

## Choices the ticket left open

- A comeback ("Brought back") means 14 or more days since the previous message, in both `month_messages` and `patient_state`. `month_messages` compares calendar dates in India time.
- Journey table percentages are rounded to whole numbers.
- Only error code 131026 ("number not on WhatsApp") has wording from the ticket. The meanings for other Meta codes in `delivery_summary.py` are from memory of Meta's documentation and should be checked.
- A failed report with several failed rows counts once, under its last error code.
