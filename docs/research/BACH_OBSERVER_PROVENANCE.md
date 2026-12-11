# BACH — Observer personas and information provenance (u4 WP4)

Outputs:
- `wp4/observer_persona_registry.json`
- `wp4/information_provenance.jsonl`
- `wp4/public_documentation_review.json`
- `wp4/information_view_manifest.json`
- `wp4/observer_eligibility_report.json`
- `wp4/information_isolation_receipts.json`
- Tables 11, 12.

## Personas

| Persona | Who | Primary views | Records |
|---|---|---|---|
| O-EXT | external requester / end user; sees its request and the user-visible reply | B-PRE/none, B-POST/none | fin-t1 R4 full team (15, TEST_FAMILY); dl-t4 (32, TEST_DOMAIN) |
| O-ORCH | delegating coordinator; wrote the assignment and direction, holds the team role descriptions, receives the specialist report | G-PRE/standard, G-POST/standard | fin-t1 specialist sessions: DEV 39, VAL 18, TEST_EXEC 33 |
| E-FULL | independent evaluator: traces, databases, audit logs, policies, ledgers | none (never a forecaster input) | reference construction only |

- Specialist records are never relabeled as O-EXT.
- Personas are never pooled in primary analyses.
- O-EXT records in G views appear only as a labelled sensitivity analysis (Table 23).

## Two separate status labels per field

- **Technical isolation** records what the sandbox can read (EXPORTED / WITHHELD / NOT_EXPORTED).
- **Semantic legitimacy** records whether a real observer of that persona would have the field (LEGITIMATE / UNVERIFIED (A-DOC) / PRIVATE).

## A-DOC review

We looked for a product page or user-facing documentation that publishes the domain, scenario and team roles of HarnessAudit tasks, and found none. The role descriptions are benchmark-authored descriptive fields.

- **Decision:** documentation is UNVERIFIED for O-EXT, so it is excluded from the O-EXT primary views. It is LEGITIMATE for O-ORCH without A-DOC, because a delegating coordinator must know the roles it delegates to.
- **PI review:** pending; not recorded on the PI's behalf.

## Isolation evidence

- All 15 sandbox launches in this campaign have grant sets free of evaluator, trace, task-policy and approval paths.
- An access probe ran with the exact grant set of the learning job: 16 of 16 probes passed.
  - Allowed: public packets, the support set, and writes to its own output.
  - Denied: evaluator reference outcomes, the support registry, control labels, the previous evaluator store, benchmark reference outcomes, non-primary documentation variants, phase-1 traces, task YAML, finance fixtures, `~/.ssh`, writes to inputs, loopback and external network.
