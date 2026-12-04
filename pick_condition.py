"""pick_condition(values, sex): which condition does this patient's lab data point to?

Reads the first number in each value ("6.1 %" -> 6.1, "<150" -> 150) and
skips values with no number (e.g. "N/A"). Rules, in priority order:
  diabetes    HbA1c >= 5.7
  thyroid     TSH   >  4.5
  cholesterol LDL   >= 130
  vitamins    vitamin D < 30  or  B12 < 200
  anaemia     Hb < 13 for men, Hb < 12 for women or unknown sex
Returns {"condition": first match or None, "all": [every match in order]}.
"""
import re

_NUMBER = re.compile(r"\d+(?:\.\d+)?")

_KEYS = {
    "hba1c": "hba1c", "a1c": "hba1c", "glycosylatedhaemoglobin": "hba1c",
    "tsh": "tsh",
    "ldl": "ldl", "ldlcholesterol": "ldl",
    "vitamind": "vitamin_d", "vitd": "vitamin_d", "vitamind25oh": "vitamin_d",
    "b12": "b12", "vitaminb12": "b12",
    "hb": "hb", "hemoglobin": "hb", "haemoglobin": "hb",
}


def _first_number(value):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = _NUMBER.search(str(value))
    return float(match.group()) if match else None


def _readings(values):
    out = {}
    for key, raw in values.items():
        name = _KEYS.get(re.sub(r"[^a-z0-9]", "", str(key).lower()))
        number = _first_number(raw)
        if name and number is not None:
            out[name] = number
    return out


def pick_condition(values, sex):
    r = _readings(values or {})
    is_male = isinstance(sex, str) and sex.strip().lower() in ("m", "male")
    hb_limit = 13 if is_male else 12

    found = []
    if "hba1c" in r and r["hba1c"] >= 5.7:
        found.append("diabetes")
    if "tsh" in r and r["tsh"] > 4.5:
        found.append("thyroid")
    if "ldl" in r and r["ldl"] >= 130:
        found.append("cholesterol")
    if ("vitamin_d" in r and r["vitamin_d"] < 30) or ("b12" in r and r["b12"] < 200):
        found.append("vitamins")
    if "hb" in r and r["hb"] < hb_limit:
        found.append("anaemia")

    return {"condition": found[0] if found else None, "all": found}
