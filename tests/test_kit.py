from datetime import date, datetime

import pytest

from privkit import dpia, dsar, plan, ropa
from privkit.breach import Breach
from privkit.model import Activity, load_activities
from privkit.report import run


def act(**kw):
    base = dict(id="X1", name="x", owner="o", purpose="p", lawful_basis="contract",
                data_categories=["name"], data_subjects=["customers"], recipients=["a"], retention="2 years")
    base.update(kw)
    return Activity(**base)


def findings(a):
    return [(f.severity, f.message) for f in ropa.check_all([a]).findings]


def test_unknown_lawful_basis_blocks():
    assert any(s == "block" for s, _ in findings(act(lawful_basis="because")))


def test_indefinite_retention_flagged():
    assert any("retention" in m for _, m in findings(act(retention="Indefinite")))


def test_special_category_note():
    assert any("Article 9" in m for _, m in findings(act(data_categories=["health"])))


def test_transfer_without_safeguard_blocks():
    assert any(s == "block" for s, _ in findings(act(transfer_country="United States")))


def test_transfer_with_scc_is_note_only():
    out = findings(act(transfer_country="India", transfer_mechanism="scc"))
    assert not any(s == "block" for s, _ in out) and any("SCC" in m for _, m in out)


def test_transfer_inside_eea_is_clean():
    assert not any("Transfer" in m for _, m in findings(act(transfer_country="Germany")))


def test_adequate_country_needs_nothing():
    assert not any(s == "block" for s, _ in findings(act(transfer_country="Japan")))


def test_derogation_is_a_fix():
    assert any(s == "fix" for s, _ in findings(act(transfer_country="Brazil", transfer_mechanism="derogation")))


def test_processor_without_dpa_blocks():
    assert any("Article 28" in m for _, m in findings(act(processor="V", dpa_signed=False)))


def test_duplicate_ids_block():
    rep = ropa.check_all([act(), act()])
    assert any("Duplicate" in f.message for f in rep.findings)


def test_dpia_required_for_large_scale_special_data():
    s = dpia.screen(act(data_categories=["health"], large_scale=True))
    assert s.required and "35(3)(b)" in s.reasons[0]


def test_dpia_two_criteria_rule():
    assert dpia.screen(act(profiling=True, new_technology=True)).required
    assert not dpia.screen(act(profiling=True)).required


def test_dpia_gap_when_not_done():
    assert dpia.screen(act(monitoring=True, large_scale=True)).gap
    assert not dpia.screen(act(monitoring=True, large_scale=True, dpia_done=True)).gap


def test_month_end_rolls_back():
    assert dsar.add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert dsar.add_months(date(2026, 11, 30), 3) == date(2027, 2, 28)
    assert dsar.add_months(date(2026, 12, 15), 1) == date(2027, 1, 15)


def test_request_due_one_month():
    r = dsar.Request("R", "access", date(2026, 10, 20), "received")
    assert r.due == date(2026, 11, 20)


def test_extension_only_counts_if_person_was_told():
    r = dsar.Request("R", "access", date(2026, 9, 30), "in_progress", complex_case=True, extension_notified=False)
    assert r.due == date(2026, 10, 30)
    r.extension_notified = True
    assert r.due == date(2026, 12, 30)


def test_request_states():
    r = dsar.Request("R", "access", date(2026, 10, 20), "in_progress")
    assert r.state(date(2026, 11, 21)) == "overdue"
    assert r.state(date(2026, 11, 15)) == "due soon"
    assert r.state(date(2026, 10, 25)) == "on track"
    r.status = "closed"
    assert r.state(date(2027, 1, 1)) == "closed"


def test_unknown_request_type_rejected(tmp_path):
    p = tmp_path / "r.csv"
    p.write_text("id,kind,received,status\nR1,delete-me,2026-10-01,received\n")
    with pytest.raises(ValueError):
        dsar.load_requests(p)


def test_breach_clock():
    b = Breach(datetime(2026, 12, 1, 9, 0), "risk")
    assert b.authority_deadline == datetime(2026, 12, 4, 9, 0)
    assert not b.tell_individuals
    assert Breach(datetime(2026, 12, 1), "high").tell_individuals
    assert Breach(datetime(2026, 12, 1), "unlikely").authority_deadline is None


def test_breach_hours_left():
    b = Breach(datetime(2026, 12, 1, 9, 0), "risk")
    assert b.hours_left(datetime(2026, 12, 3, 9, 0)) == 24


def test_plan_skips_weekends_and_chains():
    phases = plan.build(date(2026, 12, 5))  # a Saturday
    assert phases[0].start == date(2026, 12, 7)
    assert phases[0].end == date(2026, 12, 8)
    for a, b in zip(phases, phases[1:]):
        assert b.start > a.end
    assert all(p.start.weekday() < 5 and p.end.weekday() < 5 for p in phases)


def test_rag_rules():
    p = plan.Phase("x", date(2026, 12, 1), date(2026, 12, 11), "")
    assert plan.rag(p, date(2026, 11, 30)) == "not started"
    p.done_pct = 50
    assert plan.rag(p, date(2026, 12, 6)) == "green"
    assert plan.rag(p, date(2026, 12, 7)) == "amber"
    assert plan.rag(p, date(2026, 12, 8)) == "red"
    assert plan.rag(p, date(2026, 12, 11)) == "red"
    p.done_pct = 100
    assert plan.rag(p, date(2026, 12, 11)) == "done"


def test_demo_report_runs():
    out = run("data", date(2026, 12, 3))
    assert "A07" in out and "biometric" in out
    assert "overdue" in out


def test_plan_command_lists_every_phase():
    from privkit.report import show_plan
    out = show_plan(date(2026, 12, 7))
    assert out.count("\n") == len(plan.PHASES) - 1
    assert "Close plan" in out
