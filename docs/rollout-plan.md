# Rollout plan: support copilot (fictional insurer, 60 agents)

Scope: an agent-assist and customer-deflection copilot answering from the approved knowledge base. Phase 1 is read-only, no actions on customer records.

## 30 / 60 / 90 days

| Window | Goal | Activities | Exit gate |
|---|---|---|---|
| Days 1-30 Prepare | Ready to pilot safely | Data protection impact assessment; knowledge-base clean-up with named owners; baseline KPIs measured for 4 weeks; disclosure wording approved; red-team set run; agent training v1 | DPIA signed; baseline captured; red-team pass; training attendance at least 90% of pilot agents |
| Days 31-60 Pilot | Prove value on about 25% of tickets with a control group | Pilot agents only; weekly QA sample; daily stand-up for the first 2 weeks; feedback button; fix top 10 retrieval misses | Gates below pass on the last two weeks, with intervals, not point estimates |
| Days 61-90 Scale | Roll out to about 80% and hand over to operations | Phased by queue; champion network; runbook and on-call; monthly cost review; decide phase 2 (actions) separately | Gates hold at scale; owner for each KPI named; phase 2 gets its own risk review |

## Go / no-go gates (proposals to agree with the business)

| Gate | Threshold | Why |
|---|---|---|
| QA-flagged answers | at most 3% | Wrong answers are the main customer-harm path |
| Takeover rate of deflected tickets | at most 10% | A high rate means deflection is pushing work back to people |
| CSAT, copilot minus control | at least -0.15 | Protect experience while saving effort |
| Agent minutes per ticket | lower than control | The business case |

The dashboard in this repo computes these on synthetic data. On that data the QA gate **fails** on the last two weeks (3.4% against 3%), and the small weekly samples are the reason to use an interval and a minimum volume instead of a single weekly number.

## RACI

| Activity | Sponsor | Product owner | Support ops lead | Security | DPO / Legal | Platform eng | Change manager |
|---|---|---|---|---|---|---|---|
| Business case and gates | A | R | C | I | I | C | C |
| DPIA and disclosure wording | I | C | I | C | A/R | I | I |
| Knowledge-base ownership | I | C | A/R | I | I | C | I |
| Red-team and release checks | I | C | I | A/R | C | R | I |
| Training and comms | I | C | R | I | I | I | A |
| Weekly KPI review | I | A | R | C | I | C | C |
| Go / no-go decisions | A | R | R | C | C | C | C |

R responsible, A accountable, C consulted, I informed.

## Training and communications

- **Agents:** 2-hour workshop (what the copilot is for, how to read citations, when to ignore it, how to flag a wrong answer), then supervised shifts in week 1. Over-reliance is as much a risk as avoidance, so the training includes cases where the copilot is wrong.
- **Team leads:** how to read the dashboard, how to run the weekly QA sample, escalation path.
- **Customers:** disclosure at the start of chat that they are talking to an AI assistant, and a visible way to reach a person.
- **Comms cadence:** kickoff note, weekly "what we changed because of your feedback", end-of-pilot readout. Position it as assistance for agents, and say plainly what will and will not change for jobs; do not leave that to rumour.
