"""Reserve model-call slots and conservative dollar allowances durably before paid requests."""
import datetime as dt
import json
import os
import pathlib
import unittest

PATH = pathlib.Path("data/budget.json")
DAY_LIMIT = 24
MONTH_LIMIT = 744
PER_CYCLE = 3
# Owner authorized a one-time $20 operating envelope, not a monthly refill.
# Leave $5 unallocated for previous usage, billing variance, and other unknowns.
OPERATING_LIMIT_CENTS = 2000
HOLDBACK_CENTS = 500
NEW_RESERVATION_LIMIT_CENTS = OPERATING_LIMIT_CENTS - HOLDBACK_CENTS
RESERVATION_CENTS = 3
MAX_PAYLOAD_BYTES = 20000
MAX_OUTPUT_TOKENS = 1200
APPROVED_MODEL = "gpt-4.1-mini"
# A conservative reservation, not a provider invoice. At $0.80 / $3.20 per
# million input / output tokens, 20,000 request bytes + 1,200 output tokens
# cost less than $0.02 assuming text-only tokens and normal framing; reserve $0.03.
# Prices and prepaid cutoffs are external; no auto top-up is authorized.

def reserve(previous, now):
    day = now.date().isoformat()
    month = day[:7]
    day_used = int(previous.get("day_reserved", 0)) if previous.get("day") == day else 0
    month_used = int(previous.get("month_reserved", 0)) if previous.get("month") == month else 0
    if day_used < 0 or month_used < 0:
        raise ValueError("Invalid budget")
    lifetime_used = int(previous.get("lifetime_reserved_cents", 0))
    if lifetime_used < 0 or lifetime_used > NEW_RESERVATION_LIMIT_CENTS:
        raise ValueError("Invalid lifetime reserve")
    remaining_slots = (NEW_RESERVATION_LIMIT_CENTS - lifetime_used) // RESERVATION_CENTS
    granted = max(0, min(PER_CYCLE, DAY_LIMIT - day_used, MONTH_LIMIT - month_used, remaining_slots))
    return {"day": day, "month": month, "day_reserved": day_used + granted,
            "month_reserved": month_used + granted, "day_limit": DAY_LIMIT,
            "month_limit": MONTH_LIMIT, "cycle_limit": PER_CYCLE,
            "granted": granted, "last_reservation": now.isoformat(),
            "operating_limit_cents": OPERATING_LIMIT_CENTS,
            "holdback_cents": HOLDBACK_CENTS,
            "new_reservation_limit_cents": NEW_RESERVATION_LIMIT_CENTS,
            "lifetime_reserved_cents": lifetime_used + granted * RESERVATION_CENTS,
            "reservation_cents": RESERVATION_CENTS,
            "budget_exhausted": remaining_slots <= granted,
            "auto_recharge_authorized": False,
            "run_id": os.environ.get("GITHUB_RUN_ID", "local"),
            "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT", "local"),
            "note": "Conservative reservations from activation, including unused or failed calls. Never reset automatically. Not actual billed dollars; verify provider balance separately. No recharge authorized."}

def main():
    prior = json.loads(PATH.read_text()) if PATH.exists() else {}
    record = reserve(prior, dt.datetime.now(dt.timezone.utc))
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps(record, indent=2) + "\n")
    with open(os.environ["GITHUB_ENV"], "a") as f:
        f.write("JARVIS_ALLOWED_CALLS=" + str(record["granted"]) + "\n")
    print(f"Reserved {record['granted']} calls; lifetime {record['lifetime_reserved_cents']}/{NEW_RESERVATION_LIMIT_CENTS} cents; day {record['day_reserved']}/{DAY_LIMIT}")

class BudgetTests(unittest.TestCase):
    def test_limits(self):
        now = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)
        self.assertEqual(reserve({}, now)["granted"], 3)
        prior = {"day": "2026-12-20", "month": "2026-12", "day_reserved": 23, "month_reserved": 743}
        self.assertEqual(reserve(prior, now)["granted"], 1)
        self.assertEqual(reserve(reserve(prior, now), now)["granted"], 0)
        self.assertEqual(reserve(reserve(prior, now), now + dt.timedelta(days=12))["granted"], 3)

    def test_lifetime_budget_never_resets(self):
        now = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)
        prior = {"lifetime_reserved_cents": 1497}
        first = reserve(prior, now)
        self.assertEqual(first["granted"], 1)
        self.assertEqual(first["lifetime_reserved_cents"], 1500)
        later = reserve(first, now + dt.timedelta(days=45))
        self.assertEqual(later["granted"], 0)
        self.assertEqual(later["lifetime_reserved_cents"], 1500)
        self.assertTrue(later["budget_exhausted"])
    def test_bad_ledger_fails_closed(self):
        now = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)
        with self.assertRaises(ValueError):
            reserve({"lifetime_reserved_cents":-1}, now)
        self.assertLessEqual(20000*0.80/1000000 + 1200*3.20/1000000, RESERVATION_CENTS/100)

if __name__ == "__main__":
    main()
