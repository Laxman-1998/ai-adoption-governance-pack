# Architecture (C4, drawn as Mermaid flowcharts)

Level 1, context:

```mermaid
flowchart LR
  cust([Customer]) -->|asks| chat[Support chat channel]
  agent([Support agent]) -->|uses| desk[Agent desktop]
  chat --> copilot
  desk --> copilot
  subgraph copilot[Support copilot system]
    c[Copilot service]
  end
  c -->|reads| kb[(Knowledge base)]
  c -->|reads, masked| crm[(CRM / ticketing)]
  c -->|calls| llm[[Hosted language model]]
  ops([Ops and QA]) -->|reviews| dash[KPI dashboard]
  c -->|events| dash
```

Level 2, containers:

```mermaid
flowchart TB
  ui[Chat widget and agent panel] --> api[Copilot API]
  api --> guard[Input and output guard: PII masking, injection screen, disclosure]
  guard --> orch[Orchestrator: retrieval, prompt, citation check, refusal]
  orch --> idx[(Search index with security trimming)]
  orch --> model[[Model endpoint]]
  api --> log[(Event log: no raw PII)]
  log --> kpi[KPI pipeline] --> dash[Dashboard and Power BI]
  kb[(Knowledge base, owned articles)] -->|index job| idx
  qa[QA sampling] --> log
```

Trust boundaries: customer text and retrieved articles are untrusted data. Only the orchestrator talks to the model. Phase 1 has no tool that changes customer records; phase 2 tools go through a policy layer like the one in `safe-agent-runtime`.

Related repos: `azure-rag-evals` (retrieval and answer evaluation), `llm-eval-observability` (latency, cost, regression gate), `safe-agent-runtime` (permissions and approval for later action tools), `mcp-support-desk-server` (scoped access to ticket data).
