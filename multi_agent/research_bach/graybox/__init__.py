"""BACH gray-box campaign: enforced public-only forecasting against independent effect-aware references.

Layout (see docs/research/BACH_GRAYBOX_INFORMATION_PROTOCOL.md):
  evaluator.py      privileged reference construction (E-FULL); never imported by forecasters
  regimes.py        field audit and whitelisted public evidence packets (B-PRE/G-PRE/B-POST/G-POST)
  sandbox.py        Landlock + network-namespace isolation for forecaster processes
  observability.py  floor / gap / headroom / verification-planning mathematics (WP4/WP5/WP12)
  statforecast.py   B0-B7 statistical forecasters (forecaster side; packets + dev feedback only)
  llmforecast.py    A0-A8 frozen-LLM forecasting procedures (forecaster side)
"""
