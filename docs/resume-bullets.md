# Resume Bullets — Synthetic Test Data Generator

## Option A — AI QA Engineer / Test Data focus

- Built a seed-based synthetic test data framework (Python, pytest, stdlib only)
  generating customer profiles, ML feature sets, LLM API payloads, and 47+
  deliberate edge cases (null, boundary, invalid type, SQL injection, XSS, extreme
  numeric); exports to CSV and JSON with schema validation and metadata headers

## Option B — AI SDET / QA Automation focus

- Implemented four generator types with configurable class imbalance, distribution
  shape (Box-Muller Gaussian, log-normal income), and drift simulation; SchemaValidator
  validates generated records against field-level contracts covering type, range,
  length, substring, and allowed-value rules

## Option C — GenAI QA / ML QA focus

- Designed a drifted dataset generator that shifts feature distributions by a
  configurable mean offset — enabling unit testing of PSI drift detection checks
  against data that is known to have drifted and data that is known to be stable;
  all generators are deterministic via seed for full test reproducibility

## Notes on Usage

- Strongest talking point: "Reproducibility is non-negotiable in QA. A test that
  found a bug must be reproducible. I built every generator with a seed parameter
  so the same seed always produces identical data — the test that failed on
  Tuesday is guaranteed to reproduce on Wednesday."
- For ML-focused roles: "The drifted batch feature generates production-like data
  from a shifted distribution so you can test your drift detection framework against
  data you know has drifted, not just data you hope hasn't."
