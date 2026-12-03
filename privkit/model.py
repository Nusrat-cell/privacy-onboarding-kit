from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

# Article 6(1) lawful bases, as short codes used in the data files.
LAWFUL_BASES = {
    "consent": "6(1)(a)",
    "contract": "6(1)(b)",
    "legal_obligation": "6(1)(c)",
    "vital_interests": "6(1)(d)",
    "public_task": "6(1)(e)",
    "legitimate_interests": "6(1)(f)",
}

# Article 9 special categories of data.
SPECIAL_CATEGORIES = {
    "health", "biometric", "genetic", "religion", "ethnicity",
    "political_opinion", "trade_union", "sex_life", "orientation",
}

# Countries the EU Commission treats as adequate. Kept short on purpose: the list
# changes, so a real engagement checks the Commission's current decisions.
ADEQUATE = {
    "andorra", "argentina", "canada", "faroe islands", "guernsey", "israel",
    "isle of man", "japan", "jersey", "new zealand", "south korea",
    "switzerland", "united kingdom", "uruguay",
}
EEA = {
    "austria", "belgium", "bulgaria", "croatia", "cyprus", "czechia", "denmark",
    "estonia", "finland", "france", "germany", "greece", "hungary", "iceland",
    "ireland", "italy", "latvia", "liechtenstein", "lithuania", "luxembourg",
    "malta", "netherlands", "norway", "poland", "portugal", "romania",
    "slovakia", "slovenia", "spain", "sweden",
}


@dataclass
class Activity:
    """One row of the record of processing activities (Article 30)."""
    id: str
    name: str
    owner: str
    purpose: str
    lawful_basis: str
    data_categories: list[str]
    data_subjects: list[str]
    recipients: list[str]
    retention: str
    transfer_country: str = ""
    transfer_mechanism: str = ""
    large_scale: bool = False
    monitoring: bool = False
    profiling: bool = False
    new_technology: bool = False
    dpia_done: bool = False
    processor: str = ""
    dpa_signed: bool = False


def _split(value: str) -> list[str]:
    return [p.strip().lower() for p in value.split(";") if p.strip()]


def _flag(value: str) -> bool:
    return value.strip().lower() in {"yes", "y", "true", "1"}


def load_activities(path: str | Path) -> list[Activity]:
    rows: list[Activity] = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(Activity(
                id=r["id"].strip(), name=r["name"].strip(), owner=r["owner"].strip(),
                purpose=r["purpose"].strip(), lawful_basis=r["lawful_basis"].strip().lower(),
                data_categories=_split(r["data_categories"]), data_subjects=_split(r["data_subjects"]),
                recipients=_split(r["recipients"]), retention=r["retention"].strip(),
                transfer_country=r.get("transfer_country", "").strip(),
                transfer_mechanism=r.get("transfer_mechanism", "").strip().lower(),
                large_scale=_flag(r.get("large_scale", "")), monitoring=_flag(r.get("monitoring", "")),
                profiling=_flag(r.get("profiling", "")), new_technology=_flag(r.get("new_technology", "")),
                dpia_done=_flag(r.get("dpia_done", "")), processor=r.get("processor", "").strip(),
                dpa_signed=_flag(r.get("dpa_signed", "")),
            ))
    return rows


@dataclass
class Finding:
    activity: str
    severity: str  # "block", "fix" or "note"
    message: str


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def add(self, activity: str, severity: str, message: str) -> None:
        self.findings.append(Finding(activity, severity, message))

    def count(self, severity: str) -> int:
        return sum(1 for f in self.findings if f.severity == severity)


def today() -> date:
    return date.today()
