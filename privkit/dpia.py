"""DPIA screening (GDPR Article 35)."""
from __future__ import annotations

from dataclasses import dataclass

from .model import SPECIAL_CATEGORIES, Activity


@dataclass
class Screening:
    activity: str
    required: bool
    reasons: list[str]
    done: bool

    @property
    def gap(self) -> bool:
        return self.required and not self.done


def screen(a: Activity) -> Screening:
    """Count the triggers. Article 35(3) lists three cases that always need a DPIA;
    the supervisory authorities' guidance adds that two or more risk criteria are usually enough."""
    reasons: list[str] = []
    special = bool(set(a.data_categories) & SPECIAL_CATEGORIES)
    always = False

    if a.profiling and a.large_scale:
        reasons.append("large-scale profiling with possible significant effects (35(3)(a))")
        always = True
    if special and a.large_scale:
        reasons.append("large-scale special category data (35(3)(b))")
        always = True
    if a.monitoring and a.large_scale:
        reasons.append("large-scale systematic monitoring (35(3)(c))")
        always = True

    criteria = []
    if a.profiling:
        criteria.append("profiling")
    if special:
        criteria.append("sensitive data")
    if a.monitoring:
        criteria.append("systematic monitoring")
    if a.large_scale:
        criteria.append("large scale")
    if a.new_technology:
        criteria.append("new technology")

    required = always or len(criteria) >= 2
    if required and not always:
        reasons.append("two or more risk criteria: " + ", ".join(criteria))
    return Screening(a.id, required, reasons, a.dpia_done)
