# ADR 2: Measure with a same-week control group

Status: accepted. Context: before/after comparisons mix the copilot's effect with seasonality and mix of ticket types. Decision: route a share of tickets to copilot-enabled agents and compare with the rest in the same weeks. Consequences: needs routing support and fairness checks on which tickets go where; gives a defensible estimate. Weekly samples are small, so use intervals.
