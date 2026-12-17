"""Independent reference model. No D365 connection or X++ runtime."""
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

AS_OF = date(2026, 12, 18)
INACTIVE = {"Resolved", "Closed"}


def fixtures():
    with Path(__file__).with_name("lines.csv").open() as source:
        return list(csv.DictReader(source))


class Queue:
    def __init__(self, thresholds=(4, 8, 15)):
        medium, high, critical = thresholds
        if not 0 < medium < high < critical:
            raise ValueError("Thresholds must strictly increase from a positive value")
        self.thresholds = thresholds
        self.cases = {}
        self.history = []

    def event(self, key, message):
        self.history.append((key, message, self.cases[key].copy()))

    def evaluate(self, row, today=AS_OF):
        key = row["company"], row["source"]
        old = self.cases.get(key, {})
        active = bool(old) and old["status"] not in INACTIVE
        due = row["confirmed"] or row["requested"]
        days = (today - date.fromisoformat(due)).days if due else 0
        remaining = Decimal(row["ordered"]) - Decimal(row["received"])
        if days <= 0 or remaining <= 0 or row["status"] != "Backorder":
            if active:
                old.update(status="Resolved", days=0, remaining=remaining, due=due)
                self.event(key, "Resolved")
            return None

        risk = ("Low", "Medium", "High", "Critical")[sum(days >= t for t in self.thresholds)]
        case = old.copy() if active else dict(status="New", owner="", promise=None)
        case.update(risk=risk, remaining=remaining, days=days, due=due)
        if risk == "Critical" or (case["promise"] and case["promise"] < today):
            case["status"] = "Escalated"
        self.cases[key] = case
        if not active or any(old[k] != case[k] for k in ("risk", "remaining", "due", "status")):
            self.event(key, "Changed" if active else "Detected")
        return risk

    def act(self, key, user, note, promise=None, close=False, today=AS_OF):
        case = self.cases[key]
        if not note.strip() or not user:
            raise ValueError("User and reason required")
        if close:
            if case["status"] != "Resolved":
                raise ValueError("Resolve first")
            case["status"] = "Closed"
        else:
            if case["status"] in INACTIVE:
                raise ValueError("Case is inactive")
            if promise and promise < today and promise != case["promise"]:
                raise ValueError("Promise is in the past")
            if case["status"] != "Escalated":
                case["status"] = "InFollowUp" if case["owner"] or promise else "Assigned"
            case.update(owner=user, promise=promise)
        self.event(key, note)


if __name__ == "__main__":
    print("Offline simulation |", AS_OF)
    queue = Queue()
    rows = fixtures()
    for line in rows:
        if queue.evaluate(line):
            record = queue.cases[line["company"], line["source"]]
            print(line["company"], line["po"], line["line"], record["remaining"],
                  line["unit"], record["risk"], record["status"])
    key = ("USMF", "102")
    queue.act(key, "buyer", "Supplier commits to balance today", AS_OF)
    queue.evaluate(rows[1], date(2026, 12, 19))
    queue.evaluate(dict(rows[1], received="100"), date(2026, 12, 20))
    queue.act(key, "lead", "Receipt verified", close=True)
    print("USMF PO-51001 / 2:", " -> ".join(c["status"] for k, _, c in queue.history if k == key))
