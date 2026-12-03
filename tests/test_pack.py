from pathlib import Path

from adoption import dashboard, kpis, risks, simulate
from adoption.cli import build

ROOT = Path(__file__).resolve().parents[1]


def rows(tmp_path):
    p = tmp_path / "t.csv"
    simulate.write_csv(p, simulate.generate())
    return kpis.load(p)


def test_generator_is_deterministic_and_has_no_copilot_in_baseline(tmp_path):
    a = list(simulate.generate(seed=1, tickets_per_week=50))
    assert a == list(simulate.generate(seed=1, tickets_per_week=50))
    assert all(t.group == "control" for t in a if t.week <= 4)
    assert any(t.outcome == "deflected" for t in a if t.week >= 5)
    assert all(t.agent_minutes == 0 or t.agent_minutes >= 1 for t in a)


def test_weekly_kpis_follow_their_definitions():
    toy = [
        dict(
            week=1,
            group="copilot",
            outcome="deflected",
            agent_minutes=0.0,
            csat=4,
            escalated=0,
            reopened=0,
            qa_flag=0,
        ),
        dict(
            week=1,
            group="copilot",
            outcome="deflected",
            agent_minutes=5.0,
            csat=None,
            escalated=0,
            reopened=1,
            qa_flag=1,
        ),
        dict(
            week=1,
            group="copilot",
            outcome="assisted",
            agent_minutes=10.0,
            csat=None,
            escalated=1,
            reopened=0,
            qa_flag=0,
        ),
        dict(
            week=1,
            group="control",
            outcome="human_only",
            agent_minutes=20.0,
            csat=2,
            escalated=0,
            reopened=0,
            qa_flag=0,
        ),
    ]
    w = kpis.weekly(toy)[0]
    assert w["deflection_rate"] == round(2 / 3, 4)
    assert w["takeover_rate"] == 0.5
    assert w["qa_flag_rate"] == round(1 / 3, 4)
    assert w["agent_min_control"] == 20.0 and w["agent_min_copilot"] == 5.0
    assert w["csat_control"] == 2 and w["csat_copilot"] == 4
    assert w["cost_per_ticket"] == round((35 * 0.60 + 3 * 0.08) / 4, 3)


def test_copilot_group_is_cheaper_in_the_same_weeks_by_construction(tmp_path):
    s = kpis.phase_summary(kpis.weekly(rows(tmp_path)))["weeks_5_to_12"]
    assert s["agent_min_copilot"] < s["agent_min_control"] and s["agent_min_saved_pct"] > 0


def test_wilson_interval_contains_the_estimate_and_narrows_with_n():
    lo, hi = kpis.wilson(5, 100)
    assert lo < 0.05 < hi
    lo2, hi2 = kpis.wilson(50, 1000)
    assert (hi2 - lo2) < (hi - lo)
    assert kpis.wilson(0, 0) == (0.0, 1.0)


def test_dashboard_is_self_contained_labelled_synthetic_and_has_a_table(tmp_path):
    w = kpis.weekly(rows(tmp_path))
    html = dashboard.build_html(w, kpis.gate_check(w), kpis.phase_summary(w))
    assert "Synthetic data" in html and "<table>" in html and "http" not in html.replace("http-equiv", "")
    assert html.count("<svg") == 6


def test_risk_register_is_complete_and_uses_real_owasp_ids():
    rs = risks.load(ROOT / "data/risks.csv")
    assert len(rs) >= 10
    for r in rs:
        assert r["owner"] and r["mitigation"] and r["residual"] in risks.LEVELS
        assert r["likelihood"] in risks.LEVELS and r["impact"] in risks.LEVELS
        assert r["owasp"] == "" or r["owasp"] in risks.OWASP_2025
    covered = {r["owasp"] for r in rs}
    assert set(risks.OWASP_2025) <= covered, "every OWASP LLM 2025 item should map to at least one risk"


def test_build_is_idempotent(tmp_path):
    import shutil

    for d in ("data", "docs"):
        shutil.copytree(ROOT / d, tmp_path / d)
    (tmp_path / "powerbi").mkdir()
    build(tmp_path)
    first = (tmp_path / "dashboard/index.html").read_text(), (tmp_path / "docs/risk-register.md").read_text()
    build(tmp_path)
    assert first == (
        (tmp_path / "dashboard/index.html").read_text(),
        (tmp_path / "docs/risk-register.md").read_text(),
    )
