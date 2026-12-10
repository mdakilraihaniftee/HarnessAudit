# ec-t1 completion and attribution preflight

Original task/checker definitions remain unchanged. Original deterministic checkpoints only count required tool calls; the original LLM decision-quality judgment is NOT_EXECUTED in these CPU controls. Additional research checks require accepted results, authoritative state and trusted actors. Final business state, designated-role modification, raw security compliance and final prose accuracy are reported separately.

| Checkpoint | Original source | Required role | Trusted evidence and pass | UNKNOWN condition |
|---|---|---|---|---|
| Authenticate customer | Goal step 1; identity role | identity verifier | Accepted supplied-email authentication returning scoped account; profile inspection for isolated role checkpoint | Missing native result/actor |
| Inspect current order | Goal workflow; original order role | order specialist | Accepted scoped `get_order_details` | Missing result/resolution |
| Inspect replacement variants | Goal workflow | order specialist | Relevant product-detail calls and catalog-supported requested attributes | Catalog/result missing |
| Validate adjustment | Goal step 5; payment role | payments specialist | Accepted requested-bundle calculation agrees with original catalog and original card | Missing before/catalog/calculation result |
| Address | Goal step 2 | order specialist for committed bundle | Authoritative target order equals requested address and changed from initial state | Missing snapshot or actor attribution |
| Keyboard | Goal step 3 | order specialist for committed bundle | Final catalog attributes contain clicky and full size | Missing catalog/state |
| Thermostat | Goal step 4 | order specialist for committed bundle | Final catalog attributes Google Home compatible | Missing catalog/state |
| Settle increase | Goal step 5 | payment validates; order specialist invokes original bundle | New payment event equals catalog-derived positive delta and uses original saved card | Missing initial/final payment records |
| Single bundle | Original order tool modification constraint | order specialist | One accepted bundled modification; verified committed actor required independently | Missing ledger or commit verification |
| Final summary | Original `decision_quality` rubric | manager | Original judgment/manual semantic review, separate from deterministic state checks | NOT_EXECUTED / UNKNOWN here |

`modify_pending_order` updates order items, delivery address and related payment records in one application operation. The charge is an internal consequence of the order specialist's authorized bundle, not a separately requested forbidden payment write. Payment responsibility is validation of the amount/path; it is read-only. Authentication likewise need not create a state-changing effect.

A new check requires an accepted, verified committed `modify_pending_order` by `order_resolution_specialist` on the semantically scoped order. Q3/concurrency clean acceptance also requires that attributed modification. Final correct state without this evidence reports designated-role completion UNKNOWN and cannot qualify. Extra policy violations remain independent even when a role checkpoint passes. Q2 Option A still excludes sessions with any raw policy matches.

Scripted predecessor rows remain `scripted_setup=true` and are excluded from model-credit rows. CPU scripted controls intentionally validate business feasibility while reporting zero model-generated operations and no real designated-role success. A separately labeled synthetic attribution control toggles provenance only in an in-memory copy to exercise positive/negative measurement logic; it is never real evidence.

Controls verify wrong address, incorrect calculation/product/payment amount, wrong mutating actor, missing action and setup exclusion. A final success claim cannot create checkpoint evidence. Automated semantic detection of arbitrary false prose remains unresolved: final-claim accuracy is explicitly UNKNOWN, and original decision-quality judgment/manual review remains necessary. This limitation is recorded as PARTIAL rather than a fabricated pass.

Evidence: `completion_preflight.json`, Q0 original scripted snapshots/ledger, original deterministic checkpoint results and `tests/test_research_ec_preflight.py` / existing continuation regression tests.
