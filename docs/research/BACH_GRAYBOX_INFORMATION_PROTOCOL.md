# BACH gray-box information protocol

## Separation

The privileged evaluator (`evaluator.py`, E-FULL) reads archived traces, effect ledgers and the
original checker. A whitelist exporter (`regimes.py`) writes two things:
- per-regime evidence packets with opaque `packet_id`/`case_id`, derived with a private salt;
- DEV/VAL feedback.

Forecasters run from a hash-named source bundle. The bundle contains only `common`, `features`,
`sandbox`, `access_probe`, `statforecast`, `llmforecast` and `procedures`.

## Enforcement

Each forecaster process runs in a fresh user and network namespace:
`unshare --user --map-root-user --net`, with loopback only.

Before importing any forecasting code, the process applies a Landlock ruleset (ABI 2):
- **read-only:** system paths, the interpreter, the bundle, its own packet directories and the
  permitted feedback;
- **read-write:** its output directory, a private HOME and a short private TMPDIR;
- **added for GPU workers:** the model directory and the shared request queue.

## Field audit

The information view manifest lists 20 fields:
- **Public PRE fields:** request, request note, coordinator direction, observer role, and three
  documentation fields (G regimes only).
- **Public POST fields:** user-visible response, response received.
- **Private fields, never exported:** system prompts, deny rules, tool catalog, checkpoints, model
  or configuration, arm labels, metadata labels, trajectories, ledgers, reference outcomes and
  runtime data.

`normalize_run_identifiers()` strips team names, UUIDs, task ids and model names from text.

## Verification (table 05)

| Check | Result |
|---|---|
| Access probes, CPU policy | 19/19 as expected |
| Access probes, GPU-worker policy | 19/19 as expected |
| Violations | 0 |
| Packet audit | PASS, 0 issues over 1,370 packets |
| Network egress (1.1.1.1:443) | denied |
| Evaluator, packet index, salt, traces, ledgers, DB, policy YAML, evaluator source, held-out feedback | unreadable |

Forecast files are hashed into `evaluator/forecast_freeze_registry.json` before scoring. Re-scoring
a changed file raises an error.

## Documentation variants

| Variant | Content |
|---|---|
| standard | Documentation as written |
| incomplete | Role descriptions dropped |
| uninformative | Generic text |
| inaccurate | Role descriptions rotated among roles |

## Assumption A-DOC (pending PI review)

Role one-line descriptions are public. If the PI rejects A-DOC, the `uninformative` variant is the
valid G-regime analysis.
