# Auditor interface diagnostic

The development design compares the original response, an evidence glossary,
a compact five-field JSON schema, a 256-token allowance, and the combined
interface. All configurations use three model seeds with the same temperature
and nucleus setting. The compact format separates probability, decision,
citations, verification request, and uncertainty reason. A categorical
unknown can retain a forecast. A null forecast or invalid schema uses the
registered 0.5 estimator fallback without changing the stored raw response.

The combined interface had the lowest diagnostic effective Brier and the
largest raw forecast count. The held-out-trajectory comparison froze that
interface before execution. The decoder samples unconstrained text, then a
strict parser validates its schema, probability range, and references.
The 0.5 fallback count and response caps are available by arm.
[Diagnostic and comparison report](BACH_VARIANCE_AWARE_RESULTS.md)
