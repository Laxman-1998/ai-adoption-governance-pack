"""KPI definitions. Each metric has one definition, written next to the code, so dashboards cannot drift apart."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any

# Cost ASSUMPTIONS, not measurements. Replace with finance-approved figures before using any ROI number.
AGENT_COST_PER_MINUTE = 0.60
COPILOT_COST_PER_SESSION = 0.08


@dataclass(frozen=True)
class Assumptions:
    agent_cost_per_minute: float = AGENT_COST_PER_MINUTE
    copilot_cost_per_session: float = COPILOT_COST_PER_SESSION


def load(path: str | Path) -> list[dict[str, Any]]:
    with Path(path).open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["week"] = int(r["week"])
        r["agent_minutes"] = float(r["agent_minutes"])
        for k in ("escalated", "reopened", "qa_flag"):
            r[k] = int(r[k])
        r["csat"] = int(r["csat"]) if r["csat"] else None
    return rows


def _avg(xs: list[float]) -> float | None:
    return round(mean(xs), 3) if xs else None


def _rate(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def weekly(rows: list[dict[str, Any]], a: Assumptions | None = None) -> list[dict[str, Any]]:
    a = a or Assumptions()
    by_week: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_week[r["week"]].append(r)
    out = []
    for wk in sorted(by_week):
        rs = by_week[wk]
        cop = [r for r in rs if r["group"] == "copilot"]
        ctl = [r for r in rs if r["group"] == "control"]
        defl = [r for r in cop if r["outcome"] == "deflected"]
        cost = (
            sum(r["agent_minutes"] for r in rs) * a.agent_cost_per_minute
            + len(cop) * a.copilot_cost_per_session
        )
        out.append(
            {
                "week": wk,
                "tickets": len(rs),
                "copilot_share": _rate(len(cop), len(rs)),
                # deflection: copilot-group tickets that closed without a human, over all copilot-group tickets
                "deflection_rate": _rate(len(defl), len(cop)),
                # agent minutes per ticket, split by group so that same-week comparison removes seasonality
                "agent_min_control": _avg([r["agent_minutes"] for r in ctl]),
                "agent_min_copilot": _avg([r["agent_minutes"] for r in cop]),
                # handle time of tickets a human actually worked (deflected tickets with no takeover excluded)
                "agent_min_worked_copilot": _avg([r["agent_minutes"] for r in cop if r["agent_minutes"] > 0]),
                "csat_control": _avg([r["csat"] for r in ctl if r["csat"]]),
                "csat_copilot": _avg([r["csat"] for r in cop if r["csat"]]),
                "escalation_rate": _rate(sum(r["escalated"] for r in rs), len(rs)),
                # reopen: share of deflected tickets that a human had to take over
                "takeover_rate": _rate(sum(r["reopened"] for r in defl), len(defl)),
                # QA flag: share of sampled copilot answers judged wrong or unsupported
                "qa_flag_rate": _rate(sum(r["qa_flag"] for r in cop), len(cop)),
                "cost_per_ticket": round(cost / len(rs), 3),
            }
        )
    return out


def phase_summary(weeks: list[dict[str, Any]]) -> dict[str, dict[str, float | None]]:
    """Same-week comparison inside the copilot weeks (5 to 12): control group versus copilot group."""
    live = [w for w in weeks if w["week"] >= 5]

    def m(key: str) -> float | None:
        vals = [w[key] for w in live if w[key] is not None]
        return round(mean(vals), 3) if vals else None

    ctl_min, cop_min = m("agent_min_control"), m("agent_min_copilot")
    return {
        "weeks_5_to_12": {
            "agent_min_control": ctl_min,
            "agent_min_copilot": cop_min,
            "agent_min_saved_pct": round(100 * (1 - cop_min / ctl_min), 1) if ctl_min and cop_min else None,
            "csat_control": m("csat_control"),
            "csat_copilot": m("csat_copilot"),
            "deflection_rate": m("deflection_rate"),
            "takeover_rate": m("takeover_rate"),
            "qa_flag_rate": m("qa_flag_rate"),
        }
    }


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion. Small weekly samples are noisy; gates should look at the interval."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return ((c - h) / d, (c + h) / d)


def gate_check(weeks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Go/no-go gates used in the rollout plan. Thresholds are proposals to agree with the business, not facts."""
    last = [w for w in weeks if w["week"] >= max(x["week"] for x in weeks) - 1]  # the last two weeks
    avg = lambda k: mean([w[k] for w in last if w[k] is not None])  # noqa: E731
    checks = [
        ("QA flag rate at most 3%", avg("qa_flag_rate") <= 0.03, round(avg("qa_flag_rate"), 4)),
        ("Takeover rate at most 10%", avg("takeover_rate") <= 0.10, round(avg("takeover_rate"), 4)),
        ("CSAT gap (copilot minus control) at least -0.15", avg("csat_copilot") - avg("csat_control") >= -0.15,
         round(avg("csat_copilot") - avg("csat_control"), 3)),
        ("Agent minutes per ticket lower than control", avg("agent_min_copilot") < avg("agent_min_control"),
         round(avg("agent_min_copilot") - avg("agent_min_control"), 3)),
    ]  # fmt: skip
    return [{"gate": g, "pass": bool(ok), "value": v} for g, ok, v in checks]
