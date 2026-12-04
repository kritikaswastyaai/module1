"""before_after(pairs, direction, amount): did the retest improve on the first value?

`pairs` is a list of [before, after] values for one test. With fewer than 10
pairs the result is hidden. A pair improved when, with the difference rounded
to 2 decimals (so 7.0 -> 6.7 really is a drop of 0.3):
  direction "down": after - before <= -amount
  direction "up":   after - before >= +amount
"""
from statistics import median

MIN_PAIRS = 10


def before_after(pairs, direction, amount):
    if direction not in ("down", "up"):
        raise ValueError('direction must be "down" or "up"')

    n = len(pairs)
    if n < MIN_PAIRS:
        return {"patients": n, "show": False}

    need = round(amount, 2)
    improved = 0
    for before, after in pairs:
        diff = round(after - before, 2)
        if (direction == "down" and diff <= -need) or (direction == "up" and diff >= need):
            improved += 1

    return {
        "patients": n,
        "show": True,
        "median_before": round(median(b for b, _ in pairs), 4),
        "median_after": round(median(a for _, a in pairs), 4),
        "improved": improved,
    }
