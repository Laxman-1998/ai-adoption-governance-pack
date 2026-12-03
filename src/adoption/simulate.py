"""Generate a synthetic 12-week support dataset for a fictional insurer.

Every effect in the output (deflection rates, handle-time savings, CSAT differences, error rates) comes from the
ASSUMPTIONS below, which are choices made by the author. The dataset exists to exercise the KPI pipeline and the
dashboard. It is not evidence about how much a real copilot helps.
"""

from __future__ import annotations

import csv
import random
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

SEED = 42
START = date(2026, 1, 5)  # a Monday
WEEKS = 12

# category: (share of tickets, mean agent minutes, max deflection probability for a well-tuned copilot)
CATEGORIES = {
    "password_reset": (0.20, 6.0, 0.65),
    "billing_question": (0.20, 9.0, 0.35),
    "claim_status": (0.20, 7.0, 0.55),
    "policy_change": (0.15, 14.0, 0.20),
    "technical_issue": (0.15, 16.0, 0.15),
    "complaint": (0.10, 22.0, 0.03),
}
CHANNELS = ["chat", "email", "web_form"]
# share of tickets routed to copilot-enabled agents: baseline, pilot, rollout
COPILOT_SHARE = {range(1, 5): 0.0, range(5, 9): 0.25, range(9, 13): 0.80}
ASSIST_TIME_SAVING = 0.12  # assisted (not deflected) tickets take 12% fewer agent minutes
BASE_CSAT, DEFLECTED_CSAT_DELTA, ASSISTED_CSAT_DELTA = 4.2, -0.25, 0.05
DEFLECTED_TAKEOVER_RATE = 0.06  # deflected conversations a human has to reopen
QA_FLAG_RATE = 0.025  # copilot answers a QA sampler flags as wrong or unsupported
CSAT_RESPONSE_RATE = 0.35


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    week: int
    day: str
    category: str
    channel: str
    group: str  # control | copilot
    outcome: str  # human_only | assisted | deflected
    agent_minutes: float
    csat: str
    escalated: int
    reopened: int
    qa_flag: int


FIELDS = list(Ticket.__annotations__)


def _share(week: int) -> float:
    return next(v for r, v in COPILOT_SHARE.items() if week in r)


def generate(seed: int = SEED, tickets_per_week: int = 500) -> Iterator[Ticket]:
    rng = random.Random(seed)
    cats, weights = list(CATEGORIES), [CATEGORIES[c][0] for c in CATEGORIES]
    n = 0
    for week in range(1, WEEKS + 1):
        quality = (
            min(1.0, 0.70 + 0.04 * (week - 4)) if week > 4 else 0.0
        )  # knowledge base improves with tuning
        for _ in range(int(tickets_per_week * rng.uniform(0.92, 1.08))):
            n += 1
            cat = rng.choices(cats, weights)[0]
            _, mean_min, max_defl = CATEGORIES[cat]
            group = "copilot" if rng.random() < _share(week) else "control"
            minutes = max(1.0, rng.lognormvariate(0, 0.35) * mean_min)
            outcome, reopened, flag = "human_only", 0, 0
            csat_mean = BASE_CSAT
            if group == "copilot":
                if rng.random() < max_defl * quality:
                    outcome, minutes, csat_mean = "deflected", 0.0, BASE_CSAT + DEFLECTED_CSAT_DELTA
                    reopened = int(rng.random() < DEFLECTED_TAKEOVER_RATE)
                    if reopened:
                        minutes = max(1.0, rng.lognormvariate(0, 0.35) * mean_min * 0.7)
                else:
                    outcome, minutes = "assisted", minutes * (1 - ASSIST_TIME_SAVING)
                    csat_mean = BASE_CSAT + ASSISTED_CSAT_DELTA
                flag = int(rng.random() < QA_FLAG_RATE)
            escalated = int(rng.random() < (0.04 + 0.10 * (cat in ("complaint", "technical_issue"))))
            csat = ""
            if rng.random() < CSAT_RESPONSE_RATE:
                csat = str(min(5, max(1, round(rng.gauss(csat_mean, 0.9)))))
            day = START + timedelta(days=7 * (week - 1) + rng.randrange(5))
            yield Ticket(
                f"S-{n:05d}", week, day.isoformat(), cat, rng.choice(CHANNELS), group, outcome,
                round(minutes, 1), csat, escalated, reopened, flag,
            )  # fmt: skip


def write_csv(path: str | Path, rows: Iterator[Ticket] | list[Ticket]) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for t in rows:
            w.writerow([getattr(t, k) for k in FIELDS])
            count += 1
    return count
