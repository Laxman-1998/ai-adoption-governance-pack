"""Risk register: data/risks.csv is the source, docs/risk-register.md is generated and checked by tests."""

from __future__ import annotations

import csv
from pathlib import Path

OWASP_2025 = {
    "LLM01": "Prompt Injection", "LLM02": "Sensitive Information Disclosure", "LLM03": "Supply Chain",
    "LLM04": "Data and Model Poisoning", "LLM05": "Improper Output Handling", "LLM06": "Excessive Agency",
    "LLM07": "System Prompt Leakage", "LLM08": "Vector and Embedding Weaknesses", "LLM09": "Misinformation",
    "LLM10": "Unbounded Consumption",
}  # fmt: skip
LEVELS = {"low": 1, "medium": 2, "high": 3}


def load(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def score(r: dict[str, str]) -> int:
    return LEVELS[r["likelihood"]] * LEVELS[r["impact"]]


def markdown(rows: list[dict[str, str]]) -> str:
    head = "| ID | Risk | OWASP LLM 2025 | EU AI Act / GDPR | L | I | Score | Mitigation | Owner | Residual |\n|---|---|---|---|---|---|---|---|---|---|\n"
    body = "\n".join(
        f"| {r['id']} | {r['risk']} | {r['owasp'] or 'n/a'}{' ' + OWASP_2025[r['owasp']] if r['owasp'] else ''} | {r['regulation'] or 'n/a'} "
        f"| {r['likelihood']} | {r['impact']} | {score(r)} | {r['mitigation']} | {r['owner']} | {r['residual']} |"
        for r in sorted(rows, key=lambda r: -score(r))
    )
    return head + body + "\n"
