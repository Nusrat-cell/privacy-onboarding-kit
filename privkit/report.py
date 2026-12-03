from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from . import dpia, dsar, plan, ropa
from .model import load_activities


def run(folder: str, on: date) -> str:
    base = Path(folder)
    activities = load_activities(base / "activities.csv")
    requests = dsar.load_requests(base / "requests.csv")

    rep = ropa.check_all(activities)
    lines = [f"Privacy onboarding report for {on.isoformat()}", ""]
    lines.append(f"Register: {len(activities)} activities, {rep.count('block')} blocking, {rep.count('fix')} to fix, {rep.count('note')} notes")
    for sev in ("block", "fix", "note"):
        for f in rep.findings:
            if f.severity == sev:
                lines.append(f"  [{sev.upper()}] {f.activity}: {f.message}")

    lines += ["", "DPIA screening"]
    gaps = 0
    for a in activities:
        s = dpia.screen(a)
        if s.required:
            tag = "MISSING" if s.gap else "done"
            lines.append(f"  {s.activity} {tag}: " + "; ".join(s.reasons))
            gaps += s.gap
    lines.append(f"  {gaps} assessment(s) still missing")

    counts = dsar.summarise(requests, on)
    lines += ["", "Requests from people (one-month clock)",
              "  " + ", ".join(f"{k}: {v}" for k, v in counts.items())]
    for r in requests:
        if r.state(on) in {"overdue", "due soon"}:
            lines.append(f"  {r.id} ({r.kind}) {r.state(on)}, due {r.due.isoformat()}")
    return "\n".join(lines)


def show_plan(start: date) -> str:
    rows = [f"{p.name:<26}{p.start.isoformat()}  to  {p.end.isoformat()}" for p in plan.build(start)]
    return "\n".join(rows)


def main() -> None:
    if len(sys.argv) > 2 and sys.argv[1] == "plan":
        print(show_plan(date.fromisoformat(sys.argv[2])))
        return
    folder = sys.argv[1] if len(sys.argv) > 1 else "data"
    on = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today()
    print(run(folder, on))


if __name__ == "__main__":
    main()
