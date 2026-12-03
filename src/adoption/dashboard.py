"""Build a single-file static HTML dashboard (inline SVG, no libraries) and a Power BI ready CSV."""

from __future__ import annotations

import csv
import html
from pathlib import Path
from typing import Any

from .kpis import gate_check, phase_summary

W, H, PAD_L, PAD_R, PAD_T, PAD_B = 460, 230, 44, 70, 14, 28
SERIES_COLORS = ("var(--s1)", "var(--s2)")

CSS = """
:root{color-scheme:light;--bg:#fff;--fg:#191919;--mut:#666;--grid:#e6e6e6;--s1:#257de0;--s2:#f47230;--ok:#0a7a1f;--bad:#b3261e}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#191919;--fg:#efefef;--mut:#9c9c9c;--grid:#333;--s1:#338ced;--s2:#e76624;--ok:#4cc063;--bad:#ff8a80}}
body{font:14px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);max-width:1020px;margin:24px auto;padding:0 16px}
.banner{border:1px solid var(--mut);padding:8px 12px;border-radius:6px;color:var(--mut)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:20px;margin:20px 0}
figure{margin:0}figcaption{font-weight:600;margin-bottom:4px}
.leg{display:flex;gap:14px;color:var(--mut);font-size:12px}.leg i{display:inline-block;width:14px;height:0;border-top:2px solid;margin-right:5px;vertical-align:middle}
svg text{fill:var(--mut);font-size:11px}svg .lab{font-weight:600}
table{border-collapse:collapse}td,th{padding:4px 10px;border-bottom:1px solid var(--grid);text-align:left}
.pass{color:var(--ok)}.fail{color:var(--bad)}details{margin:16px 0}
"""


def _scale(vals: list[float], lo: float | None, hi: float | None) -> tuple[float, float]:
    a = min(vals) if lo is None else lo
    b = max(vals) if hi is None else hi
    pad = (b - a) * 0.1 or 1
    return (a - pad if lo is None else a, b + pad if hi is None else b)


def line_chart(
    title: str, weeks: list[dict[str, Any]], series: list[tuple[str, str, bool]], fmt: str, zero: bool = False
) -> str:
    """series: (label, key, dashed). Missing values (None) are skipped, so baseline weeks show a gap."""
    xs = [w["week"] for w in weeks]
    vals = [w[k] for _, k, _ in series for w in weeks if w[k] is not None]
    lo, hi = _scale(vals, 0 if zero else None, None)
    sx = lambda x: PAD_L + (x - xs[0]) / (xs[-1] - xs[0]) * (W - PAD_L - PAD_R)  # noqa: E731
    sy = lambda v: H - PAD_B - (v - lo) / (hi - lo) * (H - PAD_T - PAD_B)  # noqa: E731
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}" width="100%">']
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        out.append(
            f'<line x1="{PAD_L}" x2="{W - PAD_R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="var(--grid)"/>'
        )
        out.append(f'<text x="{PAD_L - 6}" y="{sy(v) + 4:.1f}" text-anchor="end">{format(v, fmt)}</text>')
    for x in xs:
        out.append(f'<text x="{sx(x):.1f}" y="{H - 8}" text-anchor="middle">{x}</text>')
    for (label, key, dashed), color in zip(series, SERIES_COLORS, strict=False):
        pts = [(w["week"], w[key]) for w in weeks if w[key] is not None]
        if not pts:
            continue
        d = " ".join(f"{sx(x):.1f},{sy(v):.1f}" for x, v in pts)
        dash = ' stroke-dasharray="5 3"' if dashed else ""
        out.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
        for x, v in pts:
            out.append(
                f'<circle cx="{sx(x):.1f}" cy="{sy(v):.1f}" r="4" fill="{color}" stroke="var(--bg)" stroke-width="2">'
                f"<title>{html.escape(label)}, week {x}: {format(v, fmt)}</title></circle>"
            )
        x, v = pts[-1]
        out.append(f'<text class="lab" x="{sx(x) + 8:.1f}" y="{sy(v) + 4:.1f}">{html.escape(label)}</text>')
    out.append("</svg>")
    legend = "".join(
        f'<span><i style="border-color:{c};border-top-style:{"dashed" if d else "solid"}"></i>{html.escape(lbl)}</span>'
        for (lbl, _, d), c in zip(series, SERIES_COLORS, strict=False)
    )
    n = len(series)
    leg = f'<div class="leg">{legend}</div>' if n > 1 else ""
    return f"<figure><figcaption>{html.escape(title)}</figcaption>{leg}{''.join(out)}</figure>"


def build_html(weeks: list[dict[str, Any]], gates: list[dict[str, Any]], summary: dict[str, Any]) -> str:
    s = summary["weeks_5_to_12"]
    charts = [
        line_chart(
            "Deflection rate (copilot group)",
            weeks,
            [("Deflection", "deflection_rate", False)],
            ".0%",
            zero=True,
        ),
        line_chart(
            "Agent minutes per ticket",
            weeks,
            [("Control", "agent_min_control", True), ("Copilot", "agent_min_copilot", False)],
            ".1f",
            zero=True,
        ),
        line_chart(
            "CSAT (1 to 5, about 35% respond)",
            weeks,
            [("Control", "csat_control", True), ("Copilot", "csat_copilot", False)],
            ".2f",
        ),
        line_chart(
            "Takeover rate of deflected tickets",
            weeks,
            [("Takeover", "takeover_rate", False)],
            ".0%",
            zero=True,
        ),
        line_chart(
            "QA-flagged copilot answers", weeks, [("QA flag", "qa_flag_rate", False)], ".1%", zero=True
        ),
        line_chart(
            "Cost per ticket (assumed unit costs)",
            weeks,
            [("Cost", "cost_per_ticket", False)],
            ".2f",
            zero=True,
        ),
    ]
    rows = "".join(
        f'<tr><td>{html.escape(g["gate"])}</td><td class="{"pass" if g["pass"] else "fail"}">{"PASS" if g["pass"] else "FAIL"}</td><td>{g["value"]}</td></tr>'
        for g in gates
    )
    cols = list(weeks[0])
    table = (
        "<table><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"
        + "".join("<tr>" + "".join(f"<td>{'' if w[c] is None else w[c]}</td>" for c in cols) + "</tr>" for w in weeks)
        + "</table>"
    )  # fmt: skip
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Support copilot adoption dashboard (synthetic)</title>
<style>{CSS}</style><body>
<h1>Support copilot: adoption dashboard</h1>
<p class="banner"><b>Synthetic data.</b> Fictional insurer, generated by <code>adoption.simulate</code> from assumptions the author chose.
Weeks 1 to 4 are the baseline, weeks 5 to 8 a pilot with about 25% of tickets, weeks 9 to 12 a rollout to about 80%.
Nothing here measures a real copilot.</p>
<p>Same-week comparison, weeks 5 to 12: agent minutes per ticket {s["agent_min_control"]} (control) vs {s["agent_min_copilot"]} (copilot),
{s["agent_min_saved_pct"]}% lower; CSAT {s["csat_control"]} vs {s["csat_copilot"]}; deflection {s["deflection_rate"]:.0%}.</p>
<div class="grid">{"".join(charts)}</div>
<h2>Go / no-go gates (last two weeks)</h2>
<table><tr><th>Gate</th><th>Result</th><th>Value</th></tr>{rows}</table>
<p>Weekly groups hold a few hundred tickets, and deflected tickets only about 25 to 40 per week, so single weeks swing a lot.
The gates are proposals; in a real rollout they would use an agreed interval and a minimum sample.</p>
<details><summary>Data table</summary>{table}</details>
</body></html>"""


def write_outputs(weeks: list[dict[str, Any]], out_dir: str | Path, csv_path: str | Path) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(build_html(weeks, gate_check(weeks), phase_summary(weeks)))
    with Path(csv_path).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(weeks[0]))
        w.writeheader()
        w.writerows(weeks)
