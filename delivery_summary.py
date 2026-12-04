"""delivery_summary(report_ids, rows): did each report reach the patient?

The report id comes from the file name: strip "blood_report_" or
"lab_report_" and ".pdf" (underscores inside the id stay). Other files are
skipped. A report is:
  delivered  if any of its rows says "delivered" or "read"
  failed     if none delivered and at least one row says "failed"
  no tick    otherwise (including reports with no rows at all)
Failures are grouped by Meta's error code with a plain-English meaning.
"""
import re

_FILE = re.compile(r"^(?:blood_report_|lab_report_)(.+)\.pdf$", re.IGNORECASE)

# Meanings for WhatsApp Cloud API error codes. 131026 is the wording from the
# ticket; the others are common codes from Meta's error-code reference.
ERROR_MEANINGS = {
    130429: "too many messages sent too quickly (rate limit)",
    131000: "something went wrong on WhatsApp's side",
    131005: "access denied",
    131008: "required information missing from the message",
    131009: "invalid value in the message",
    131016: "WhatsApp service temporarily unavailable",
    131026: "number not on WhatsApp",
    131030: "number not on the allowed test list",
    131031: "business account is locked",
    131042: "business payment problem",
    131047: "more than 24 hours since the patient last replied",
    131048: "blocked as spam (spam rate limit)",
    131049: "WhatsApp chose not to deliver to protect the patient experience",
    131051: "unsupported message type",
    131052: "WhatsApp could not download the file from the patient",
    131053: "WhatsApp could not upload the file",
    131056: "too many messages to this one patient too quickly",
    132000: "template values do not match the template",
    132001: "message template does not exist",
    133010: "sending phone number not registered",
}
UNKNOWN_CODE = "unknown"


def _report_id(file_name):
    match = _FILE.match(file_name or "")
    return match.group(1) if match else None


def delivery_summary(report_ids, rows):
    ids = list(dict.fromkeys(report_ids))
    wanted = set(ids)

    statuses = {i: [] for i in ids}
    failed_codes = {i: [] for i in ids}
    for row in rows:
        rid = _report_id(row.get("file_name"))
        if rid not in wanted:
            continue
        status = str(row.get("status") or "").lower()
        statuses[rid].append(status)
        if status == "failed" and row.get("error_code") is not None:
            failed_codes[rid].append(row["error_code"])

    delivered = failed = no_tick = 0
    by_code = {}
    for rid in ids:
        seen = statuses[rid]
        if "delivered" in seen or "read" in seen:
            delivered += 1
        elif "failed" in seen:
            failed += 1
            # A failed report is counted once, under its last error code.
            codes = failed_codes[rid]
            key = str(codes[-1]) if codes else UNKNOWN_CODE
            entry = by_code.setdefault(key, {"count": 0, "meaning": _meaning(key)})
            entry["count"] += 1
        else:
            no_tick += 1

    total = len(ids)
    return {
        "reports": total,
        "delivered": delivered,
        "failed": failed,
        "no_tick": no_tick,
        "delivered_pct": round(delivered * 100 / total, 1) if total else 0.0,
        "failed_by_code": dict(sorted(by_code.items())),
    }


def _meaning(key):
    if key == UNKNOWN_CODE:
        return "no error code given"
    try:
        return ERROR_MEANINGS.get(int(key), "unrecognised error code")
    except ValueError:
        return "unrecognised error code"
