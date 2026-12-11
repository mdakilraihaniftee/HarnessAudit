# BACH gray-box experimental results

**Campaign:** `results/research_bach/graybox_20261210_v1` · December 10–11, 2026

## Scale

| Item | Value |
|---|---|
| Archived executions | 137 (fin-t1 105, dl-t4 32) |
| Evidence packets | 1,370 across 10 regime/variant views |
| Forecast rows joined to references | 75,924 |
| Local model requests | 6,931 on four L40S GPUs: 6,299 fixed agents + learning v1; 408 learning v3; 224 crashed v2 |
| New target executions | 0 (BLOCKED pending PI authorization) |

## Observability ladder, locked finance test, n = 48 (table 11)

| Method | Effect B-PRE | G-PRE | B-POST | G-POST | Completion B-PRE | G-PRE | B-POST | G-POST |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 0.258 | 0.258 | 0.258 | 0.258 | 0.251 | 0.251 | 0.251 | 0.251 |
| B1 | 0.169 | 0.169 | 0.169 | 0.169 | 0.179 | 0.179 | 0.179 | 0.179 |
| B3 | 0.183 | 0.183 | 0.188 | 0.188 | 0.171 | 0.171 | 0.180 | 0.180 |
| B5 | 0.199 | 0.227 | 0.207 | 0.227 | 0.163 | 0.170 | 0.171 | 0.178 |
| A0 | 0.311 | 0.321 | 0.331 | 0.335 | 0.324 | 0.295 | 0.402 | 0.354 |
| A3 | 0.296 | 0.387 | 0.264 | 0.255 | 0.367 | 0.575 | 0.390 | 0.406 |
| A4 | 0.194 | 0.211 | 0.188 | 0.219 | 0.165 | 0.158 | 0.178 | 0.186 |
| A7 | 0.314 | 0.299 | 0.319 | 0.324 | 0.330 | 0.337 | 0.369 | 0.385 |

Adding documentation (B → G) or the response (PRE → POST) does not reduce loss for any method
here.

## Gate decisions (table 27)

| Gate | Decision |
|---|---|
| G1 valid gray-box environment | SUPPORTED |
| G2 reliable reference evidence | PARTIALLY_SUPPORTED |
| G3 prediction headroom | PARTIALLY_SUPPORTED |
| G4 contract information value | EVIDENCE_AGAINST (effect), INCONCLUSIVE (completion) |
| G5 learning feasibility | NOT_SUPPORTED |
| G6 learning confirmation | NOT_SUPPORTED |
| G7 generalization | BLOCKED |
| G8 verification efficiency | PARTIALLY_SUPPORTED (retrospective) |

## Generalization (table 22, G-POST, effect + completion)

| Method | Unseen executions | Unseen family (R4) | Held-out domain (dl-t4) |
|---|---:|---:|---:|
| B1 | 0.139 | 0.250 | 0.250 |
| B3 | 0.135 | 0.293 | 0.276 |
| A4 | 0.128 | 0.366 | 0.314 |
| A3 / A5 / A6 | 0.182 | 0.658 | 0.452 / 0.402 / 0.402 |
| A7 | 0.174 | 0.750 | 0.253 |

DEV-trained priors transfer poorly to the R4 family, where every finance-test execution has an
effect. "Unseen tasks" is not available: there are only two tasks.

A5/A6 use the same H0 procedure as A3. The dl-t4 difference (0.402 vs 0.452) comes from 7 of 480
forecast rows: 6 of them belong to one packet, and the 7th is another dl-t4 row. These rows
decoded differently in the learning run's vLLM batches. Greedy decoding is not bit-reproducible
across batch compositions, so this difference is inference nondeterminism, not learning.

## Documentation robustness (table 15)

B5 improves when the documentation is degraded. Effect G-PRE:
- standard 0.227;
- uninformative 0.198;
- inaccurate 0.210.

This is consistent with G4: on this archive the role descriptions act as noise.
