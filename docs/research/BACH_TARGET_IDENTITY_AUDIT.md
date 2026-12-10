# Target identity and local checkpoint audit

The stored historical identity remains
`TARGET_V1R4:213a034dc8892db73dda01a606e6781965a6a3d0c4bb2d4cb3b7b66c66749cf8`.
A read-only recomputation compared every top-level manifest field and recursively
compared the inference configuration. The only differences were `git` provenance,
the configuration's `sources` list (the frozen invocation recorded two environment
overrides), and the resulting identity. All other recorded fields, including source,
task, prompt and schema hashes, model revision, sampling and limits, matched. This
is a comparison of the fields captured by that manifest, not proof that every possible
unrecorded behavior-affecting property is identical. The frozen record was not changed.
The full comparison is `results/research_phase2/final_audit/identity_comparison.json`.

The M32 frozen record identifies
`TARGET_V1R4_M32:20e6c5c1b30d7c84148e17b16d9f56e70890bd0091ecc2cb18d6ac25d5294a4e`
and the recorded revision `9216db5781bf21249d130ec9da846c4624c16137`. The local
17-shard checkpoint was rehashed offline: every shard matches its content-addressed
cache name, with expected total bytes, architecture, layer count and KV heads. See
`results/research_phase2/final_audit/independent_validation/target_qualification/M32/model_validation.json`.
The campaign process record specifies that exact snapshot and the traces identify the
served model as Qwen/Qwen3-32B. These records are strong execution evidence but cannot
independently authenticate remote source provenance. No model was fetched here.

**Receipt correction:** during the previous audit, a pre-existing test called
`download.validate(..., hash_blobs=False)` against the real cache and overwrote the
existing `model_validation.json` with a reduced check. This was an unintended test
side effect. The prior record was observed before that call, but its original bytes
were not retained by this audit. The new independent full hash receipt is written to
a separate audit directory; it does not recreate or backdate the overwritten record.
The test now substitutes an absent-cache fixture and cannot overwrite this receipt.
