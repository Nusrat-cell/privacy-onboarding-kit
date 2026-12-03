"""Data subject request tracking (GDPR Articles 12 to 22)."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

REQUEST_TYPES = {
    "access": "Article 15",
    "rectification": "Article 16",
    "erasure": "Article 17",
    "restriction": "Article 18",
    "portability": "Article 20",
    "objection": "Article 21",
}
OPEN = {"received", "identity_check", "in_progress"}


def add_months(d: date, months: int) -> date:
    """Same day number in a later month, or the last day of that month if it does not exist."""
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    for day in (d.day, 30, 29, 28):
        try:
            return date(year, month, day)
        except ValueError:
            continue
    raise ValueError("unreachable")


@dataclass
class Request:
    id: str
    kind: str
    received: date
    status: str
    complex_case: bool = False
    extension_notified: bool = False

    @property
    def due(self) -> date:
        """One month from receipt. Article 12(3) allows two more months for complex cases,
        but only if the person is told within the first month."""
        if self.complex_case and self.extension_notified:
            return add_months(self.received, 3)
        return add_months(self.received, 1)

    def days_left(self, on: date) -> int:
        return (self.due - on).days

    def state(self, on: date) -> str:
        if self.status not in OPEN:
            return "closed"
        left = self.days_left(on)
        if left < 0:
            return "overdue"
        if left <= 7:
            return "due soon"
        return "on track"


def load_requests(path: str | Path) -> list[Request]:
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            kind = r["kind"].strip().lower()
            if kind not in REQUEST_TYPES:
                raise ValueError(f"{r['id']}: unknown request type '{kind}'")
            out.append(Request(
                id=r["id"].strip(), kind=kind, received=date.fromisoformat(r["received"].strip()),
                status=r["status"].strip().lower(),
                complex_case=r.get("complex", "").strip().lower() in {"yes", "true", "1"},
                extension_notified=r.get("extension_notified", "").strip().lower() in {"yes", "true", "1"},
            ))
    return out


def summarise(requests: list[Request], on: date) -> dict[str, int]:
    counts = {"overdue": 0, "due soon": 0, "on track": 0, "closed": 0}
    for r in requests:
        counts[r.state(on)] += 1
    return counts
