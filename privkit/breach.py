"""Personal data breach clock (GDPR Articles 33 and 34)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Breach:
    aware_at: datetime
    risk: str  # "unlikely", "risk" or "high"

    @property
    def authority_deadline(self) -> datetime | None:
        """72 hours from becoming aware, unless a risk to people is unlikely."""
        if self.risk == "unlikely":
            return None
        return self.aware_at + timedelta(hours=72)

    @property
    def tell_individuals(self) -> bool:
        """Article 34: tell the people affected when the risk is high."""
        return self.risk == "high"

    def hours_left(self, now: datetime) -> float | None:
        d = self.authority_deadline
        return None if d is None else (d - now).total_seconds() / 3600
