# Discovery workshop and estimate (template with a worked example)

## Agenda (half day)

1. 30 min: goals and constraints (what must be true in 90 days).
2. 45 min: walk 10 real ticket types: volume, handle time, who resolves them, where knowledge lives.
3. 30 min: data and access: systems, owners, privacy constraints, languages.
4. 30 min: risks and rules: sectors rules, disclosure, escalation, what the AI must never do.
5. 45 min: success measures and baseline: which KPIs, who owns them, how to measure before starting.
6. 30 min: scope the pilot: queues, agents, timeline, decision rights.

## Questions that change the estimate

How many knowledge sources and how clean? Who owns the content? Is single sign-on available? Which languages? Is there an existing ticket API? Who approves the DPIA and how long does that take? Is there an environment for testing?

## Worked estimate (fictional, based on the assumptions in this repo)

| Item | Assumption | Estimate |
|---|---|---|
| Volume | 500 tickets/week, 6 categories | |
| Baseline handle time | about 12 min/ticket on average (synthetic) | about 100 agent hours/week |
| Pilot scope | 25% of tickets for 4 weeks | |
| Build | retrieval service, guard, UI integration, KPI pipeline | 6-8 weeks, 2 engineers + 0.5 architect + 0.5 PM |
| Content clean-up | 150 articles, owner review | 3 weeks, 1 knowledge manager part-time |
| Compliance | DPIA, disclosure, red-team | 2 weeks elapsed, mostly waiting on reviewers |
| Run cost | assumed 0.08 per copilot session | about 10 per week at pilot volume |

Confidence: low until the baseline is measured. The estimate should be a range with the assumptions listed, and replaced after week 2 of discovery.
