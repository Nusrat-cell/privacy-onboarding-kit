"""Onboarding plan for a privacy platform rollout: phases, close plan and weekly status."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

PHASES = [
    ("Kick-off", 2, "Agree scope, owners and the first three workshops. Confirm who signs off each phase."),
    ("Data mapping workshops", 10, "One session per department. Fill the register with the owners in the room, not afterwards."),
    ("Assessments", 10, "Run DPIA screening and vendor reviews on the activities the mapping flagged."),
    ("Request handling setup", 5, "Set up the request intake, the identity check step and the one-month clock."),
    ("Consent and cookies", 5, "Match what the website sets against what the register says."),
    ("Training and handover", 5, "Teach the owners the register. Hand over the open findings with a named person for each."),
    ("Close plan", 3, "Review against the success criteria agreed at kick-off and record what was left open."),
]


@dataclass
class Phase:
    name: str
    start: date
    end: date
    note: str
    done_pct: int = 0


def build(start: date) -> list[Phase]:
    """Lay the phases end to end, skipping weekends. Durations are working days."""
    phases = []
    cursor = start
    while cursor.weekday() >= 5:
        cursor += timedelta(days=1)
    for name, days, note in PHASES:
        s = cursor
        e = s
        remaining = days - 1
        while remaining > 0:
            e += timedelta(days=1)
            if e.weekday() < 5:
                remaining -= 1
        phases.append(Phase(name, s, e, note))
        cursor = e + timedelta(days=1)
        while cursor.weekday() >= 5:
            cursor += timedelta(days=1)
    return phases


def rag(phase: Phase, on: date) -> str:
    """Green when on time, amber when under 20 points behind a straight line, red beyond that."""
    if on < phase.start:
        return "not started"
    total = max((phase.end - phase.start).days, 1)
    elapsed = min((on - phase.start).days, total)
    expected = round(100 * elapsed / total)
    if phase.done_pct >= 100:
        return "done"
    gap = expected - phase.done_pct
    if gap <= 0:
        return "green"
    if gap < 20:
        return "amber"
    return "red"
