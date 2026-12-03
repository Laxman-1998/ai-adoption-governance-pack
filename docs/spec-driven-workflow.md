# Spec-driven delivery with an AI coding assistant

A workflow for building features with Claude Code (or a similar assistant) without losing control of quality. This is a process description. I have not measured productivity gains from it and make no claim about them.

1. **Spec first.** One page per feature: problem, users, acceptance criteria written as testable statements, non-goals, risks (reference `docs/risk-register.md`).
2. **Plan.** The assistant proposes a plan and the files it will touch; a human edits it. Anything touching data access, permissions or prompts gets a named reviewer.
3. **Tests before code.** Acceptance criteria become failing tests first. For LLM behaviour, add eval cases (see `azure-rag-evals`) rather than only unit tests.
4. **Small diffs.** One task per branch, assistant commits with a co-author trailer so provenance is visible in history.
5. **Gates in CI.** Lint, tests, regression eval with a failing threshold, dependency scan. The assistant cannot merge; a human reviews every pull request.
6. **Guardrails on the assistant itself.** Least-privilege credentials, no production secrets in the working directory, command allow-lists, review of any generated shell or infrastructure change.
7. **Measure the process, not just the output.** Track lead time, change failure rate, review rework and escaped defects per month, and compare against the previous quarter before claiming any benefit.

Known risks: plausible but wrong code, test suites that only mirror the implementation, reviewers rubber-stamping large diffs, and secrets leaking into prompts. The mitigations above address these but do not remove them.
