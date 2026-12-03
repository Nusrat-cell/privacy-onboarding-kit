"""Checks on the record of processing activities (GDPR Article 30)."""
from __future__ import annotations

from .model import ADEQUATE, EEA, LAWFUL_BASES, SPECIAL_CATEGORIES, Activity, Report


def check_activity(a: Activity, report: Report) -> None:
    if not a.purpose:
        report.add(a.id, "fix", "No purpose written down. Article 30 asks for it, and every other check depends on it.")
    if a.lawful_basis not in LAWFUL_BASES:
        report.add(a.id, "block", f"Lawful basis '{a.lawful_basis}' is not one of the six in Article 6(1).")
    if not a.retention or a.retention.lower() in {"tbd", "unknown", "n/a", "indefinite"}:
        report.add(a.id, "fix", "No usable retention period. 'Indefinite' or 'TBD' will not survive an audit.")
    if not a.recipients:
        report.add(a.id, "note", "No recipients listed. Fine if data stays inside the team, but confirm it.")

    special = sorted(set(a.data_categories) & SPECIAL_CATEGORIES)
    if special:
        report.add(a.id, "note", f"Special category data ({', '.join(special)}): Article 9 needs a second condition on top of the Article 6 basis.")
    if a.lawful_basis == "consent" and a.profiling:
        report.add(a.id, "note", "Consent used for profiling: check the consent is specific, informed and as easy to withdraw as to give.")

    _check_transfer(a, report)
    _check_processor(a, report)


def _check_transfer(a: Activity, report: Report) -> None:
    country = a.transfer_country.lower()
    if not country or country in EEA:
        return
    mech = a.transfer_mechanism
    if country in ADEQUATE:
        if mech and mech != "adequacy":
            report.add(a.id, "note", f"{a.transfer_country} has an adequacy decision, so '{mech}' is not needed.")
        return
    if mech in {"scc", "bcr"}:
        report.add(a.id, "note", f"Transfer to {a.transfer_country} relies on {mech.upper()}: keep the transfer impact assessment on file.")
    elif mech == "derogation":
        report.add(a.id, "fix", f"Transfer to {a.transfer_country} relies on an Article 49 derogation. These are meant for occasional transfers, not routine ones.")
    else:
        report.add(a.id, "block", f"Transfer to {a.transfer_country} has no adequacy decision and no safeguard (SCC or BCR) recorded.")


def _check_processor(a: Activity, report: Report) -> None:
    if a.processor and not a.dpa_signed:
        report.add(a.id, "block", f"Processor '{a.processor}' used without a signed data processing agreement (Article 28).")


def check_all(activities: list[Activity]) -> Report:
    report = Report()
    seen: set[str] = set()
    for a in activities:
        if a.id in seen:
            report.add(a.id, "block", "Duplicate activity id. Two rows with one id will hide each other in the register.")
        seen.add(a.id)
        check_activity(a, report)
    return report
