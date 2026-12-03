from __future__ import annotations

import argparse
from pathlib import Path

from . import dashboard, kpis, risks, simulate


def build(root: Path) -> None:
    simulate.write_csv(root / "data/tickets.csv", simulate.generate())
    weeks = kpis.weekly(kpis.load(root / "data/tickets.csv"))
    dashboard.write_outputs(weeks, root / "dashboard", root / "powerbi/kpis_weekly.csv")
    rows = risks.load(root / "data/risks.csv")
    reg = (root / "docs/risk-register.md").read_text().split("<!-- table -->")[0]
    (root / "docs/risk-register.md").write_text(reg + "<!-- table -->\n" + risks.markdown(rows))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="adoption")
    p.add_argument("cmd", choices=["build"])
    p.add_argument("--root", default=".")
    a = p.parse_args(argv)
    build(Path(a.root))
    print("built data/tickets.csv, dashboard/index.html, powerbi/kpis_weekly.csv, docs/risk-register.md")
    return 0
