# ADR 4: Keep the model behind a thin interface

Status: accepted. Decision: the orchestrator calls a provider interface (Azure OpenAI, other hosted, or self-hosted behind an OpenAI-compatible API). Consequences: model changes are a configuration change gated by the regression eval, not a rewrite. Cost: some provider-specific features are unavailable.
