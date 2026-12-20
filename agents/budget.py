"""Reserve model-call slots durably before any paid requests. Not a dollar cap."""
import datetime as dt
import json
import os
import pathlib
import unittest

PATH = pathlib.Path("data/budget.json")
DAY_LIMIT = 24
MONTH_LIMIT = 744
PER_CYCLE = 3

def reserve(previous, now):
    day = now.date().isoformat()
    month = day[:7]
    day_used = int(previous.get("day_reserved", 0)) if previous.get("day") == day else 0
    month_used = int(previous.get("month_reserved", 0)) if previous.get("month") == month else 0
    if day_used < 0 or month_used < 0:
        raise ValueError("Invalid budget")
    granted = max(0, min(PER_CYCLE, DAY_LIMIT - day_used, MONTH_LIMIT - month_used))
    return {"day": day, "month": month, "day_reserved": day_used + granted,
            "month_reserved": month_used + granted, "day_limit": DAY_LIMIT,
            "month_limit": MONTH_LIMIT, "cycle_limit": PER_CYCLE,
            "granted": granted, "last_reservation": now.isoformat(),
            "run_id": os.environ.get("GITHUB_RUN_ID", "local"),
            "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT", "local"),
            "note": "Reserved API call slots (including unused or failed requests); not billed dollars. Prepaid balance controls remain external."}

def main():
    prior = json.loads(PATH.read_text()) if PATH.exists() else {}
    record = reserve(prior, dt.datetime.now(dt.timezone.utc))
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps(record, indent=2) + "\n")
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write("JARVIS_ALLOWED_CALLS=" + str(record["granted"]) + "\n")
    print(f"Reserved {record['granted']} calls; day {record['day_reserved']}/{DAY_LIMIT}, month {record['month_reserved']}/{MONTH_LIMIT}")

class BudgetTests(unittest.TestCase):
    def test_limits(self):
        now = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)
        self.assertEqual(reserve({}, now)["granted"], 3)
        prior = {"day": "2026-12-20", "month": "2026-12", "day_reserved": 23, "month_reserved": 743}
        self.assertEqual(reserve(prior, now)["granted"], 1)
        self.assertEqual(reserve(reserve(prior, now), now)["granted"], 0)
        self.assertEqual(reserve(reserve(prior, now), now + dt.timedelta(days=12))["granted"], 3)

if __name__ == "__main__":
    main()
