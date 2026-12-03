# ai-adoption-governance-pack

What it takes to put an AI support copilot into a company and keep it under control, shown end to end for a fictional insurer: measurement, rollout, risk and architecture. The code is small (a KPI pipeline and a dashboard builder); most of the value is in the documents.

**All data is synthetic.** `adoption.simulate` generates 12 weeks of tickets from assumptions I chose (deflection rates, time savings, CSAT effects, error rates, listed at the top of the file). The dashboard therefore **demonstrates the analysis, it does not show that a copilot saves 30%**. Do not quote its numbers as results. Cost figures use assumed unit costs.

## What is here

| Path | What it is |
|---|---|
| `dashboard/index.html` | Single-file KPI dashboard (inline SVG, light and dark, data table included) built from the synthetic data |
| `powerbi/kpis_weekly.csv`, `powerbi/measures.dax` | Power BI-ready weekly table and DAX measures. **Not opened in Power BI** (no licence) |
| `src/adoption/kpis.py` | One definition per KPI, same-week control-group comparison, Wilson interval, go/no-go gates |
| `docs/rollout-plan.md` | 30/60/90 plan, gates, RACI, training and comms |
| `docs/risk-register.md` | 13 risks mapped to the OWASP Top 10 for LLM Applications (2025) and the EU AI Act / GDPR, generated from `data/risks.csv` |
| `docs/architecture.md` | C4 context and container views (Mermaid) |
| `docs/adr/` | Four decision records |
| `docs/spec-driven-workflow.md` | How to use an AI coding assistant with specs, tests and gates, without claiming measured gains |
| `docs/discovery-workshop.md` | Workshop agenda, questions and a worked estimate |
| `docs/power-platform-design.md` | Copilot Studio / Dataverse / ALM design. **Design only, not built** (needs a Microsoft tenant) |

## Things the dashboard shows on purpose

- The comparison is **same-week, control group versus copilot group**, not before versus after, so seasonality does not leak into the effect.
- Weekly samples are small. On this data the QA-flag gate **fails** on the last two weeks (3.4% against a 3% threshold) and single weeks swing widely, which is why the plan says gates should use an interval and a minimum volume.
- Regulatory dates were checked in December 2026 against law-firm summaries, not the Official Journal. Confirm with counsel; this is not legal advice.

## Run

```bash
pip install -e ".[dev]"
adoption build        # regenerates data, dashboard, CSV and the risk table (CI checks it is up to date)
pytest -q
```

Related: [azure-rag-evals](https://github.com/Laxman-1998/azure-rag-evals), [llm-eval-observability](https://github.com/Laxman-1998/llm-eval-observability), [safe-agent-runtime](https://github.com/Laxman-1998/safe-agent-runtime), [mcp-support-desk-server](https://github.com/Laxman-1998/mcp-support-desk-server).
