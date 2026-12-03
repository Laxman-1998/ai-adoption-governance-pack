# Power Platform and Copilot Studio design (design only, not built)

I have not built this: it needs a Microsoft 365 tenant with Copilot Studio and Dataverse licences, which I do not have. The design shows how the same system would map onto the Microsoft stack. Product names and limits change often, so verify against current Microsoft documentation before building.

## Environments and ALM

Dev, test and production environments; solutions exported from dev and imported as managed solutions; deployment through pipelines with approval between test and production; connection references and environment variables instead of hard-coded endpoints.

## Dataverse tables

| Table | Key columns | Notes |
|---|---|---|
| Copilot session | id, channel, started at, outcome (deflected, assisted, handed off), agent id | No message text stored by default |
| QA review | session, reviewer, flag (correct, unsupported, wrong), reason | Weekly sample |
| Knowledge article | id, owner, review due, status | Drives content ownership |
| Feedback | session, rating, comment | From agents and customers |

Security: role-based access, column security on anything personal, auditing enabled, retention policy agreed with the DPO.

## Copilot Studio

Topics for greeting and disclosure, handoff to a person, and fallback. Generative answers grounded on approved knowledge sources only, with citations shown. Handoff topic on low confidence or sensitive categories (complaint, bereavement, fraud).

## Governance

Data loss prevention policies separate business and non-business connectors; only approved connectors in the production environment; maker access limited to a named group; usage and cost reviewed monthly with the owners in the RACI.

## Reporting

`powerbi/kpis_weekly.csv` and `powerbi/measures.dax` in this repo describe the model that would sit on top of the session table.
